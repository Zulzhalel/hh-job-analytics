"""Эндпоинты навыков."""

from typing import Annotated

from fastapi import APIRouter, Query

from app.api.deps import DbSession
from app.schemas.skill import SkillRead, SkillWithStats
from app.services.skill import SkillService

router = APIRouter()


@router.get(
    "/skills",
    response_model=list[SkillWithStats],
    summary="Топ навыков с метриками востребованности",
)
def list_skills(
    db: DbSession,
    limit: Annotated[int, Query(ge=1, le=100)] = 30,
) -> list[SkillWithStats]:
    """Возвращает топ навыков по количеству вакансий с долей спроса."""
    return SkillService(db).top_skills(limit=limit)


@router.get(
    "/skills/all",
    response_model=list[SkillRead],
    summary="Все навыки",
)
def list_all_skills(
    db: DbSession,
    limit: Annotated[int, Query(ge=1, le=500)] = 100,
) -> list[SkillRead]:
    """Возвращает полный список навыков без статистики."""
    return SkillService(db).list_skills(limit=limit)
