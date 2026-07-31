"""Фабрика FastAPI-приложения и точка входа uvicorn."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import api_router
from app.api.web import router as web_router
from app.config.settings import get_settings
from app.core.exceptions import AppError, NotFoundError
from app.core.logging import get_logger, setup_logging
from app.database.session import init_db

logger = get_logger(__name__)

STATIC_DIR = Path(__file__).resolve().parent / "static"


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    """Инициализация приложения: логирование и схема БД.

    Таблицы создаются напрямую только в dev-режиме; в production
    схемой управляют миграции Alembic (см. docs/deployment.md).
    """
    settings = get_settings()
    setup_logging(settings.log_level)
    logger.info("Запуск %s v%s", settings.app_name, settings.app_version)
    if settings.debug:
        init_db()
        logger.info("DEBUG-режим: таблицы БД проверены/созданы")
    yield
    logger.info("Остановка приложения")


def create_app() -> FastAPI:
    """Создаёт и конфигурирует экземпляр FastAPI-приложения."""
    settings = get_settings()
    app = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        description=(
            "Парсер вакансий HH.ru через официальный API с аналитикой "
            "IT-рынка: статистика зарплат, топ работодателей, навыки, "
            "частота технологий и графики."
        ),
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    STATIC_DIR.mkdir(parents=True, exist_ok=True)
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

    # Сгенерированные отчёты (графики) раздаются как статика
    reports_dir = settings.reports_path
    reports_dir.mkdir(parents=True, exist_ok=True)
    app.mount("/reports", StaticFiles(directory=reports_dir), name="reports")

    @app.exception_handler(NotFoundError)
    async def not_found_handler(request: Request, exc: NotFoundError) -> JSONResponse:
        """404 для отсутствующих сущностей."""
        return JSONResponse(status_code=404, content={"detail": exc.message})

    @app.exception_handler(AppError)
    async def app_error_handler(request: Request, exc: AppError) -> JSONResponse:
        """500 для прочих прикладных ошибок."""
        logger.error("Ошибка приложения: %s", exc.message)
        return JSONResponse(status_code=500, content={"detail": exc.message})

    @app.exception_handler(RequestValidationError)
    async def validation_handler(request: Request, exc: RequestValidationError) -> JSONResponse:
        """422 с человекочитаемыми деталями валидации."""
        return JSONResponse(status_code=422, content={"detail": exc.errors()})

    app.include_router(api_router)
    app.include_router(web_router)
    return app


app = create_app()
