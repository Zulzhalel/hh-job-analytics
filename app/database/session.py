"""Подключение к базе данных и управление сессиями."""

from collections.abc import Generator
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.config.settings import get_settings


def create_app_engine(database_url: str | None = None) -> Engine:
    """Создаёт engine SQLAlchemy по строке подключения.

    Args:
        database_url: URL подключения; если не задан, берётся из настроек.

    Returns:
        Сконфигурированный :class:`sqlalchemy.engine.Engine`.
    """
    url = database_url or get_settings().database_url
    connect_args = {"check_same_thread": False} if url.startswith("sqlite") else {}
    if url.startswith("sqlite:///"):
        # SQLite не создаёт родительские директории файла сам —
        # на чистом клоне data/ может отсутствовать
        db_path = Path(url.removeprefix("sqlite:///"))
        if str(db_path) != ":memory:":
            db_path.parent.mkdir(parents=True, exist_ok=True)
    return create_engine(url, connect_args=connect_args, pool_pre_ping=True)


engine = create_app_engine()

SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,
    autoflush=False,
    expire_on_commit=False,
)


def get_db() -> Generator[Session, None, None]:
    """Генератор сессии БД для dependency injection в FastAPI.

    Yields:
        Открытая сессия; закрывается автоматически после запроса.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db() -> None:
    """Создаёт все таблицы в базе данных (для dev-режима и тестов).

    В production таблицы управляются миграциями Alembic.
    """
    from app.database.base import Base
    from app.models import city, employer, salary, skill, vacancy  # noqa: F401

    Base.metadata.create_all(bind=engine)
