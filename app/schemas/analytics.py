"""Схемы аналитики."""

from pydantic import BaseModel, Field


class SalaryStats(BaseModel):
    """Агрегированная статистика зарплат."""

    average: float | None = None
    median: float | None = None
    minimum: float | None = None
    maximum: float | None = None
    vacancies_with_salary: int = 0
    currency: str | None = None


class TopItem(BaseModel):
    """Элемент топ-выборки (работодатель, город, навык)."""

    name: str
    count: int
    avg_salary: float | None = None


class TechnologyFrequency(BaseModel):
    """Частота упоминания технологии в вакансиях."""

    technology: str
    count: int
    share: float = Field(description="Доля вакансий с упоминанием, 0..1")


class SalaryByCategory(BaseModel):
    """Статистика зарплат по категории (опыт, график, город)."""

    category: str
    average: float | None = None
    median: float | None = None
    count: int = 0


class GeneralStats(BaseModel):
    """Общая сводка по собранной базе вакансий."""

    total_vacancies: int
    total_employers: int
    total_cities: int
    total_skills: int
    salary: SalaryStats
    top_employers: list[TopItem] = Field(default_factory=list)
    top_cities: list[TopItem] = Field(default_factory=list)
    top_skills: list[TopItem] = Field(default_factory=list)
    technologies: list[TechnologyFrequency] = Field(default_factory=list)


class SalaryAnalytics(BaseModel):
    """Детальная зарплатная аналитика."""

    overall: SalaryStats
    by_experience: list[SalaryByCategory] = Field(default_factory=list)
    by_schedule: list[SalaryByCategory] = Field(default_factory=list)
    by_city: list[SalaryByCategory] = Field(default_factory=list)
    by_query: list[SalaryByCategory] = Field(default_factory=list)
