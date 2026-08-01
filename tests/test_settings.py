"""Тесты настроек приложения."""

import importlib

from app.config import settings as settings_module


def test_default_queries_parsed() -> None:
    """Список запросов по умолчанию разбивается по запятым."""
    settings = settings_module.Settings(default_search_queries="Python, Go ,Java")
    assert settings.search_queries == ["Python", "Go", "Java"]


def test_reports_and_exports_paths_created(tmp_path, monkeypatch) -> None:
    """Директории отчётов и экспортов создаются автоматически."""
    monkeypatch.setenv("REPORTS_DIR", str(tmp_path / "r"))
    monkeypatch.setenv("EXPORTS_DIR", str(tmp_path / "e"))
    settings_module.get_settings.cache_clear()
    importlib.reload(settings_module)
    settings = settings_module.Settings()
    assert settings.reports_path.exists()
    assert settings.exports_path.exists()


def test_settings_from_env(monkeypatch) -> None:
    """Переменные окружения переопределяют значения по умолчанию."""
    monkeypatch.setenv("HH_AREA_ID", "40")
    monkeypatch.setenv("LOG_LEVEL", "DEBUG")
    settings = settings_module.Settings()
    assert settings.hh_area_id == 40
    assert settings.log_level == "DEBUG"
