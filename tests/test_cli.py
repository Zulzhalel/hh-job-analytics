"""Тесты CLI (Typer)."""

from typing import Any

from typer.testing import CliRunner

from app.cli.main import app

runner = CliRunner()


class TestCli:
    """Консольные команды приложения."""

    def test_help(self) -> None:
        result = runner.invoke(app, ["--help"])
        assert result.exit_code == 0
        for command in ("parse", "analytics", "export-csv", "export-excel", "clear-db", "stats"):
            assert command in result.output

    def test_stats(self, api_client: Any, make_vacancy) -> None:
        make_vacancy()
        result = runner.invoke(app, ["stats"])
        assert result.exit_code == 0
        assert "Вакансий: 1" in result.output

    def test_analytics(self, api_client: Any, make_vacancy) -> None:
        make_vacancy(skills=["Python", "Docker"])
        result = runner.invoke(app, ["analytics"])
        assert result.exit_code == 0
        assert "Топ навыков" in result.output

    def test_export_csv(self, api_client: Any, make_vacancy, tmp_path, monkeypatch) -> None:
        make_vacancy()
        monkeypatch.setenv("EXPORTS_DIR", str(tmp_path))
        from app.config.settings import get_settings

        get_settings.cache_clear()
        result = runner.invoke(app, ["export-csv"])
        assert result.exit_code == 0
        assert "CSV сохранён" in result.output

    def test_clear_db_confirmed(self, api_client: Any, make_vacancy) -> None:
        make_vacancy()
        result = runner.invoke(app, ["clear-db", "--yes"])
        assert result.exit_code == 0
        assert "Удалено вакансий: 1" in result.output

    def test_clear_db_aborted(self, api_client: Any, make_vacancy) -> None:
        make_vacancy()
        result = runner.invoke(app, ["clear-db"], input="n\n")
        assert result.exit_code != 0

    def test_parse(self, api_client: Any, raw_vacancy: dict, monkeypatch) -> None:
        from tests.conftest import FakeHHClient

        fake = FakeHHClient(items=[raw_vacancy])
        monkeypatch.setattr(
            "app.parser.service.HHApiClient",
            lambda *args, **kwargs: fake,
        )
        result = runner.invoke(app, ["parse", "-q", "Python"])
        assert result.exit_code == 0
        assert "Результаты сбора" in result.output
        assert "Python" in result.output
