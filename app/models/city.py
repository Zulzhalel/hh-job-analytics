"""Модель города."""

from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.vacancy import Vacancy


class City(Base, TimestampMixin):
    """Город (регион) размещения вакансии."""

    __tablename__ = "cities"

    id: Mapped[int] = mapped_column(primary_key=True)
    hh_id: Mapped[int] = mapped_column(unique=True, index=True, comment="ID региона в HH.ru")
    name: Mapped[str] = mapped_column(String(255), index=True)

    vacancies: Mapped[list["Vacancy"]] = relationship(back_populates="city")

    def __repr__(self) -> str:
        """Строковое представление города."""
        return f"<City(id={self.id}, name={self.name!r})>"
