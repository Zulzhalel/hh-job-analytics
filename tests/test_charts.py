"""Тесты генерации графиков (matplotlib + plotly + wordcloud)."""

from pathlib import Path

import pytest
from sqlalchemy.orm import Session

from app.analytics.builder import AnalyticsDatasetBuilder
from app.analytics.charts import ChartGenerator
from app.config.settings import Settings


@pytest.fixture()
def charts(db_session: Session, tmp_path: Path) -> ChartGenerator:
    """Генератор графиков с выводом во временную директорию."""
    settings = Settings(reports_dir=str(tmp_path))
    return ChartGenerator(AnalyticsDatasetBuilder(db_session), settings=settings)


class TestDatasetBuilder:
    """Построение датасета из базы."""

    def test_empty_database(self, db_session: Session) -> None:
        df = AnalyticsDatasetBuilder(db_session).build()
        assert df.empty
        assert "salary_avg" in df.columns

    def test_builds_rows(self, db_session: Session, make_vacancy) -> None:
        make_vacancy(name="Python Developer", skills=["Python"])
        df = AnalyticsDatasetBuilder(db_session).build()
        assert len(df) == 1
        assert df.iloc[0]["name"] == "Python Developer"
        assert df.iloc[0]["salary_avg"] == 151_000
        assert df.iloc[0]["skill_list"] == ["Python"]

    def test_salary_summary(self, db_session: Session, make_vacancy) -> None:
        make_vacancy()
        make_vacancy()
        summary = AnalyticsDatasetBuilder(db_session).salary_summary()
        assert summary.set_index("metric").loc["count", "value"] == 2

    def test_salary_summary_empty(self, db_session: Session) -> None:
        summary = AnalyticsDatasetBuilder(db_session).salary_summary()
        assert summary.set_index("metric").loc["count", "value"] == 0


class TestChartGenerator:
    """Генерация файлов графиков."""

    def test_empty_database_returns_nothing(
        self, db_session: Session, charts: ChartGenerator
    ) -> None:
        assert charts.generate_all() == []

    def test_generates_all_charts(
        self, db_session: Session, make_vacancy, charts: ChartGenerator
    ) -> None:
        from datetime import UTC, datetime

        make_vacancy(
            name="Python Developer",
            skills=["Python", "Docker"],
            published_at=datetime(2026, 7, 1, tzinfo=UTC),
        )
        make_vacancy(
            name="Go Developer",
            skills=["Kubernetes"],
            city_name="Алматы",
            published_at=datetime(2026, 7, 15, tzinfo=UTC),
        )
        paths = charts.generate_all()
        assert len(paths) >= 6
        for path in paths:
            assert path.exists()
            assert path.stat().st_size > 0
        suffixes = {p.suffix for p in paths}
        assert ".png" in suffixes
        assert ".html" in suffixes
