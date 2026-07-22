"""Схемы зарплаты."""

from pydantic import BaseModel, ConfigDict


class SalaryRead(BaseModel):
    """Зарплатная вилка в ответах API."""

    model_config = ConfigDict(from_attributes=True)

    salary_from: int | None = None
    salary_to: int | None = None
    currency: str | None = None
    gross: bool | None = None

    @property
    def average(self) -> float | None:
        """Среднее значение вилки."""
        if self.salary_from is not None and self.salary_to is not None:
            return (self.salary_from + self.salary_to) / 2
        return self.salary_from or self.salary_to
