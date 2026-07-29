"""Эндпоинт зарплатной аналитики."""

from fastapi import APIRouter

from app.api.deps import DbSession
from app.schemas.analytics import SalaryStats
from app.services.analytics import AnalyticsService

router = APIRouter()


@router.get(
    "/salary",
    response_model=SalaryStats,
    summary="Сводная статистика зарплат",
)
def get_salary_stats(db: DbSession) -> SalaryStats:
    """Средняя, медианная, минимальная и максимальная зарплата по базе."""
    return AnalyticsService(db).general_stats().salary
