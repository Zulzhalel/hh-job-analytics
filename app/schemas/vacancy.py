"""Схемы вакансии."""

from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.city import CityRead
from app.schemas.employer import EmployerRead
from app.schemas.salary import SalaryRead
from app.schemas.skill import SkillRead


class VacancyBase(BaseModel):
    """Базовые поля вакансии."""

    name: str
    description: str | None = None
    alternate_url: str | None = None
    experience: str | None = None
    employment: str | None = None
    schedule: str | None = None
    professional_role: str | None = None


class VacancyCreate(VacancyBase):
    """Данные для создания вакансии в базе."""

    hh_id: int
    search_query: str | None = None
    published_at: datetime | None = None
    employer_hh_id: int | None = None
    city_hh_id: int | None = None
    skill_names: list[str] = Field(default_factory=list)


class VacancyRead(VacancyBase):
    """Вакансия со связанными сущностями в ответах API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    hh_id: int
    search_query: str | None = None
    published_at: datetime | None = None
    archived: bool = False
    created_at: datetime
    employer: EmployerRead | None = None
    city: CityRead | None = None
    salary: SalaryRead | None = None
    skills: list[SkillRead] = Field(default_factory=list)


class VacancyFilter(BaseModel):
    """Фильтры выборки вакансий."""

    query: str | None = Field(default=None, description="Подстрока в названии")
    city: str | None = Field(default=None, description="Название города")
    employer: str | None = Field(default=None, description="Название работодателя")
    experience: str | None = None
    employment: str | None = None
    schedule: str | None = None
    salary_from: int | None = Field(default=None, ge=0)
    salary_to: int | None = Field(default=None, ge=0)
    skill: str | None = Field(default=None, description="Навык из списка ключевых")
