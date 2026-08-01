"""Тесты сервиса отчётов."""

from sqlalchemy.orm import Session

from app.services.report import ReportService


class TestReportService:
    """Фасад аналитического контура."""

    def test_general_stats(self, db_session: Session, make_vacancy) -> None:
        make_vacancy()
        stats = ReportService(db_session).general_stats()
        assert stats.total_vacancies == 1

    def test_salary_analytics(self, db_session: Session, make_vacancy) -> None:
        make_vacancy()
        analytics = ReportService(db_session).salary_analytics()
        assert analytics.overall.average is not None

    def test_list_reports(self, db_session: Session, tmp_path) -> None:
        service = ReportService(db_session)
        reports_dir = tmp_path / "reports"
        reports_dir.mkdir()
        (reports_dir / "chart.png").write_bytes(b"fake")
        (reports_dir / "chart.html").write_text("<html></html>")
        service._charts._settings.reports_dir = str(reports_dir)
        names = [p.name for p in service.list_reports()]
        assert names == ["chart.html", "chart.png"]

    def test_list_reports_missing_dir(self, db_session: Session, tmp_path) -> None:
        service = ReportService(db_session)
        service._charts._settings.reports_dir = str(tmp_path / "missing")
        assert service.list_reports() == []
