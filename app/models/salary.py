"""Модель зарплатной вилки вакансии."""

from typing import TYPE_CHECKING

from sqlalchemy import Boolean, ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database.base import Base

if TYPE_CHECKING:
    from app.models.vacancy import Vacancy


class Salary(Base):
    """Зарплатная вилка вакансии в указанной валюте.

    Поля ``from``/``to`` хранятся как ``salary_from``/``salary_to``,
    поскольку ``from`` — зарезервированное слово Python.
    """

    __tablename__ = "salaries"

    id: Mapped[int] = mapped_column(primary_key=True)
    salary_from: Mapped[int | None] = mapped_column(Integer, nullable=True)
    salary_to: Mapped[int | None] = mapped_column(Integer, nullable=True)
    currency: Mapped[str | None] = mapped_column(String(10), nullable=True)
    gross: Mapped[bool | None] = mapped_column(Boolean, nullable=True, comment="До вычета налогов")

    vacancy_id: Mapped[int] = mapped_column(
        ForeignKey("vacancies.id", ondelete="CASCADE"),
        unique=True,
    )
    vacancy: Mapped["Vacancy"] = relationship(back_populates="salary")

    @property
    def average(self) -> float | None:
        """Среднее значение вилки; ``None``, если границы не заданы."""
        if self.salary_from is not None and self.salary_to is not None:
            return (self.salary_from + self.salary_to) / 2
        return self.salary_from or self.salary_to

    def __repr__(self) -> str:
        """Строковое представление зарплатной вилки."""
        return (
            f"<Salary(from={self.salary_from}, to={self.salary_to}, "
            f"currency={self.currency!r})>"
        )
