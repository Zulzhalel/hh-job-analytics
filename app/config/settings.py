"""Настройки приложения, загружаемые из переменных окружения и .env-файла."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    """Централизованные настройки приложения.

    Все значения можно переопределить через переменные окружения
    или файл ``.env`` в корне проекта (см. ``.env.example``).
    """

    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Application
    app_name: str = "HH.ru Job Parser & Analytics"
    app_version: str = "1.0.0"
    debug: bool = False
    log_level: str = "INFO"

    # Server
    host: str = "0.0.0.0"
    port: int = 8000

    # Database
    database_url: str = f"sqlite:///{BASE_DIR / 'data' / 'hh_analytics.db'}"

    # HeadHunter API
    hh_api_base_url: str = "https://api.hh.ru"
    hh_user_agent: str = "hh-job-analytics/1.0 (contact@example.com)"
    # Токен приложения (client credentials) — HH закрыл анонимный доступ
    # к /vacancies; получить: https://dev.hh.ru/admin → POST /oauth/token
    # с grant_type=client_credentials. Пустая строка = без авторизации.
    hh_access_token: str = ""
    hh_request_timeout: int = 30
    hh_max_retries: int = 3
    hh_retry_backoff: float = 1.5
    hh_per_page: int = 100
    hh_max_pages: int = 20
    hh_area_id: int = 113  # 113 — Россия; 40 — Казахстан; 16 — Беларусь
    hh_request_delay: float = 0.25

    # Parser defaults
    default_search_queries: str = (
        "Python,Backend,FastAPI,Django,Go,Java,Frontend,React,"
        "DevOps,Data Engineer,QA,Data Analyst,ML Engineer"
    )

    # Reports / exports
    reports_dir: str = "reports"
    exports_dir: str = "exports"
    top_n: int = 15

    @property
    def search_queries(self) -> list[str]:
        """Список поисковых запросов по умолчанию."""
        return [q.strip() for q in self.default_search_queries.split(",") if q.strip()]

    @property
    def reports_path(self) -> Path:
        """Абсолютный путь к директории с отчётами (создаётся при необходимости)."""
        path = Path(self.reports_dir)
        if not path.is_absolute():
            path = BASE_DIR / path
        path.mkdir(parents=True, exist_ok=True)
        return path

    @property
    def exports_path(self) -> Path:
        """Абсолютный путь к директории экспортов (создаётся при необходимости)."""
        path = Path(self.exports_dir)
        if not path.is_absolute():
            path = BASE_DIR / path
        path.mkdir(parents=True, exist_ok=True)
        return path


@lru_cache
def get_settings() -> Settings:
    """Возвращает кешированный экземпляр настроек приложения."""
    return Settings()
