"""Эндпоинты работодателей (компаний)."""

from typing import Annotated

from fastapi import APIRouter, Query

from app.api.deps import DbSession
from app.schemas.employer import EmployerRead, EmployerWithStats
from app.services.employer import EmployerService

router = APIRouter()


@router.get(
    "/companies",
    response_model=list[EmployerWithStats],
    summary="Топ работодателей со статистикой",
)
def list_companies(
    db: DbSession,
    limit: Annotated[int, Query(ge=1, le=100)] = 15,
) -> list[EmployerWithStats]:
    """Возвращает топ работодателей с числом вакансий и средней зарплатой."""
    return EmployerService(db).top_employers(limit=limit)


@router.get(
    "/companies/all",
    response_model=list[EmployerRead],
    summary="Все работодатели",
)
def list_all_companies(
    db: DbSession,
    limit: Annotated[int, Query(ge=1, le=500)] = 100,
) -> list[EmployerRead]:
    """Возвращает список всех работодателей без статистики."""
    return EmployerService(db).list_employers(limit=limit)


@router.get(
    "/companies/{employer_id}",
    response_model=EmployerRead,
    summary="Один работодатель по ID",
)
def get_company(employer_id: int, db: DbSession) -> EmployerRead:
    """Возвращает работодателя по первичному ключу."""
    return EmployerService(db).get_employer(employer_id)
