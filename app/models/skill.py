"""Модель навыка (ключевого умения)."""

from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.vacancy import Vacancy


class Skill(Base, TimestampMixin):
    """Ключевой навык, указанный в вакансии (например, Python, Docker)."""

    __tablename__ = "skills"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(255), unique=True, index=True)

    vacancies: Mapped[list["Vacancy"]] = relationship(
        secondary="vacancy_skills",
        back_populates="skills",
    )

    def __repr__(self) -> str:
        """Строковое представление навыка."""
        return f"<Skill(id={self.id}, name={self.name!r})>"
