"""Initial schema: employers, cities, skills, vacancies, salaries, vacancy_skills

Revision ID: 0001_initial
Revises:
Create Date: 2026-07-20 12:00:00.000000

"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0001_initial"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Создаёт все таблицы приложения."""
    op.create_table(
        "cities",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("hh_id", sa.Integer(), nullable=False, comment="ID региона в HH.ru"),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_cities_hh_id"), "cities", ["hh_id"], unique=True)
    op.create_index(op.f("ix_cities_name"), "cities", ["name"], unique=False)

    op.create_table(
        "employers",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("hh_id", sa.Integer(), nullable=False, comment="ID работодателя в HH.ru"),
        sa.Column("name", sa.String(length=500), nullable=False),
        sa.Column("url", sa.String(length=1000), nullable=True),
        sa.Column("alternate_url", sa.String(length=1000), nullable=True),
        sa.Column("logo_url", sa.String(length=1000), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("trusted", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_employers_hh_id"), "employers", ["hh_id"], unique=True)
    op.create_index(op.f("ix_employers_name"), "employers", ["name"], unique=False)

    op.create_table(
        "skills",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_skills_name"), "skills", ["name"], unique=True)

    op.create_table(
        "vacancies",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("hh_id", sa.Integer(), nullable=False, comment="ID вакансии в HH.ru"),
        sa.Column("name", sa.String(length=500), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("alternate_url", sa.String(length=1000), nullable=True),
        sa.Column("experience", sa.String(length=100), nullable=True),
        sa.Column("employment", sa.String(length=100), nullable=True),
        sa.Column("schedule", sa.String(length=100), nullable=True),
        sa.Column("professional_role", sa.String(length=255), nullable=True),
        sa.Column("search_query", sa.String(length=255), nullable=True),
        sa.Column("published_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("archived", sa.Boolean(), nullable=False),
        sa.Column("employer_id", sa.Integer(), nullable=True),
        sa.Column("city_id", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["city_id"], ["cities.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["employer_id"], ["employers.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_vacancies_hh_id"), "vacancies", ["hh_id"], unique=True)
    op.create_index(op.f("ix_vacancies_name"), "vacancies", ["name"], unique=False)
    op.create_index(
        op.f("ix_vacancies_search_query"), "vacancies", ["search_query"], unique=False
    )

    op.create_table(
        "salaries",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("salary_from", sa.Integer(), nullable=True),
        sa.Column("salary_to", sa.Integer(), nullable=True),
        sa.Column("currency", sa.String(length=10), nullable=True),
        sa.Column("gross", sa.Boolean(), nullable=True, comment="До вычета налогов"),
        sa.Column("vacancy_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["vacancy_id"], ["vacancies.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("vacancy_id"),
    )

    op.create_table(
        "vacancy_skills",
        sa.Column("vacancy_id", sa.Integer(), nullable=False),
        sa.Column("skill_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(["skill_id"], ["skills.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["vacancy_id"], ["vacancies.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("vacancy_id", "skill_id"),
    )


def downgrade() -> None:
    """Удаляет все таблицы приложения."""
    op.drop_table("vacancy_skills")
    op.drop_table("salaries")
    op.drop_index(op.f("ix_vacancies_search_query"), table_name="vacancies")
    op.drop_index(op.f("ix_vacancies_name"), table_name="vacancies")
    op.drop_index(op.f("ix_vacancies_hh_id"), table_name="vacancies")
    op.drop_table("vacancies")
    op.drop_index(op.f("ix_skills_name"), table_name="skills")
    op.drop_table("skills")
    op.drop_index(op.f("ix_employers_name"), table_name="employers")
    op.drop_index(op.f("ix_employers_hh_id"), table_name="employers")
    op.drop_table("employers")
    op.drop_index(op.f("ix_cities_name"), table_name="cities")
    op.drop_index(op.f("ix_cities_hh_id"), table_name="cities")
    op.drop_table("cities")
