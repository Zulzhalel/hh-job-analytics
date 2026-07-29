"""Сервис отчётов: связывает аналитику и генерацию графиков."""

from pathlib import Path

from sqlalchemy.orm import Session

from app.analytics.builder import AnalyticsDatasetBuilder
from app.analytics.charts import ChartGenerator
from app.core.logging import get_logger
from app.schemas.analytics import GeneralStats, SalaryAnalytics
from app.services.analytics import AnalyticsService

logger = get_logger(__name__)


class ReportService:
    """Фасад аналитического контура приложения."""

    def __init__(self, session: Session) -> None:
        """Инициализирует сервис сессией SQLAlchemy."""
        self._analytics = AnalyticsService(session)
        self._charts = ChartGenerator(AnalyticsDatasetBuilder(session))

    def general_stats(self, top_n: int = 15) -> GeneralStats:
        """Общая сводка по базе вакансий."""
        return self._analytics.general_stats(top_n)

    def salary_analytics(self) -> SalaryAnalytics:
        """Детальная зарплатная аналитика."""
        return self._analytics.salary_analytics()

    def build_reports(self) -> list[Path]:
        """Перестраивает все графики в ``reports/``; возвращает пути."""
        return self._charts.generate_all()

    def list_reports(self) -> list[Path]:
        """Возвращает список уже сгенерированных файлов отчётов."""
        reports_dir = self._charts.reports_dir
        if not reports_dir.exists():
            return []
        return sorted(
            (p for p in reports_dir.iterdir() if p.is_file()),
            key=lambda p: p.name,
        )
