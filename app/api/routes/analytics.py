"""Эндпоинты аналитики."""

from fastapi import APIRouter

from app.api.deps import DbSession
from app.schemas.analytics import GeneralStats, SalaryAnalytics
from app.services.analytics import AnalyticsService

router = APIRouter()


@router.get(
    "/analytics",
    response_model=GeneralStats,
    summary="Общая аналитика по базе вакансий",
)
def get_analytics(db: DbSession, top_n: int = 15) -> GeneralStats:
    """Сводка: счётчики, статистика зарплат, топы, частота технологий."""
    return AnalyticsService(db).general_stats(top_n=top_n)


@router.get(
    "/analytics/salary",
    response_model=SalaryAnalytics,
    summary="Зарплатная аналитика",
)
def get_salary_analytics(db: DbSession) -> SalaryAnalytics:
    """Зарплаты в разрезах опыта, графика, городов и поисковых запросов."""
    return AnalyticsService(db).salary_analytics()
