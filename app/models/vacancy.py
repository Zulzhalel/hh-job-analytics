"""Модель вакансии и таблица связи вакансий с навыками."""

from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Table, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.city import City
    from app.models.employer import Employer
    from app.models.salary import Salary
    from app.models.skill import Skill

vacancy_skills = Table(
    "vacancy_skills",
    Base.metadata,
    Column(
        "vacancy_id",
        Integer,
        ForeignKey("vacancies.id", ondelete="CASCADE"),
        primary_key=True,
    ),
    Column(
        "skill_id",
        Integer,
        ForeignKey("skills.id", ondelete="CASCADE"),
        primary_key=True,
    ),
)


class Vacancy(Base, TimestampMixin):
    """Вакансия, полученная из API HeadHunter."""

    __tablename__ = "vacancies"

    id: Mapped[int] = mapped_column(primary_key=True)
    hh_id: Mapped[int] = mapped_column(unique=True, index=True, comment="ID вакансии в HH.ru")
    name: Mapped[str] = mapped_column(String(500), index=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    alternate_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)

    experience: Mapped[str | None] = mapped_column(
        String(100), nullable=True, comment="Требуемый опыт работы"
    )
    employment: Mapped[str | None] = mapped_column(
        String(100), nullable=True, comment="Тип занятости"
    )
    schedule: Mapped[str | None] = mapped_column(
        String(100), nullable=True, comment="График работы"
    )
    professional_role: Mapped[str | None] = mapped_column(String(255), nullable=True)

    search_query: Mapped[str | None] = mapped_column(
        String(255), nullable=True, index=True, comment="Поисковый запрос, по которому найдена"
    )
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    archived: Mapped[bool] = mapped_column(Boolean, default=False)

    employer_id: Mapped[int | None] = mapped_column(
        ForeignKey("employers.id", ondelete="SET NULL"),
        nullable=True,
    )
    city_id: Mapped[int | None] = mapped_column(
        ForeignKey("cities.id", ondelete="SET NULL"),
        nullable=True,
    )

    employer: Mapped["Employer | None"] = relationship(back_populates="vacancies")
    city: Mapped["City | None"] = relationship(back_populates="vacancies")
    salary: Mapped["Salary | None"] = relationship(
        back_populates="vacancy",
        cascade="all, delete-orphan",
        uselist=False,
    )
    skills: Mapped[list["Skill"]] = relationship(
        secondary=vacancy_skills,
        back_populates="vacancies",
    )

    def __repr__(self) -> str:
        """Строковое представление вакансии."""
        return f"<Vacancy(id={self.id}, hh_id={self.hh_id}, name={self.name!r})>"
