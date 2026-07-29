"""Эндпоинты городов."""

from typing import Annotated

from fastapi import APIRouter, Query

from app.api.deps import DbSession
from app.schemas.analytics import TopItem
from app.schemas.city import CityRead
from app.services.city import CityService

router = APIRouter()


@router.get(
    "/cities",
    response_model=list[TopItem],
    summary="Топ городов по количеству вакансий",
)
def list_cities(
    db: DbSession,
    limit: Annotated[int, Query(ge=1, le=100)] = 15,
) -> list[TopItem]:
    """Возвращает топ городов с числом вакансий и средней зарплатой."""
    return CityService(db).top_cities(limit=limit)


@router.get(
    "/cities/all",
    response_model=list[CityRead],
    summary="Все города",
)
def list_all_cities(
    db: DbSession,
    limit: Annotated[int, Query(ge=1, le=500)] = 100,
) -> list[CityRead]:
    """Возвращает список всех городов без статистики."""
    return CityService(db).list_cities(limit=limit)
