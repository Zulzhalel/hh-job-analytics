"""Модель работодателя."""

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.vacancy import Vacancy


class Employer(Base, TimestampMixin):
    """Компания-работодатель, разместившая вакансию."""

    __tablename__ = "employers"

    id: Mapped[int] = mapped_column(primary_key=True)
    hh_id: Mapped[int] = mapped_column(unique=True, index=True, comment="ID работодателя в HH.ru")
    name: Mapped[str] = mapped_column(String(500), index=True)
    url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    alternate_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    logo_url: Mapped[str | None] = mapped_column(String(1000), nullable=True)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    trusted: Mapped[bool] = mapped_column(Boolean, default=False)

    vacancies: Mapped[list["Vacancy"]] = relationship(back_populates="employer")

    def __repr__(self) -> str:
        """Строковое представление работодателя."""
        return f"<Employer(id={self.id}, name={self.name!r})>"
