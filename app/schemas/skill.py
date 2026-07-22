"""Схемы навыка."""

from pydantic import BaseModel, ConfigDict


class SkillRead(BaseModel):
    """Навык в ответах API."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class SkillWithStats(SkillRead):
    """Навык со статистикой востребованности."""

    vacancies_count: int = 0
    demand_share: float = 0.0  # доля вакансий с этим навыком, 0..1
