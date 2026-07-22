"""Схемы работодателя."""

from pydantic import BaseModel, ConfigDict


class EmployerRead(BaseModel):
    """Работодатель в ответах API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    hh_id: int
    name: str
    url: str | None = None
    alternate_url: str | None = None
    logo_url: str | None = None
    trusted: bool = False


class EmployerWithStats(EmployerRead):
    """Работодатель с агрегированной статистикой по вакансиям."""

    vacancies_count: int = 0
    avg_salary: float | None = None
