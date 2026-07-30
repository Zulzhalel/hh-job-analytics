"""HTML-страницы дашборда (Jinja2)."""

from pathlib import Path

from fastapi import APIRouter, Query, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from app.api.deps import DbSession
from app.config.settings import get_settings
from app.services.analytics import AnalyticsService
from app.services.report import ReportService
from app.services.vacancy import VacancyService

TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"
templates = Jinja2Templates(directory=TEMPLATES_DIR)

router = APIRouter(include_in_schema=False)

_settings = get_settings()


@router.get("/", response_class=HTMLResponse, summary="Дашборд")
def dashboard(request: Request, db: DbSession) -> HTMLResponse:
    """Главная страница: сводные карточки и топ-листы."""
    stats = AnalyticsService(db).general_stats(top_n=10)
    return templates.TemplateResponse(
        "index.html",
        {"request": request, "stats": stats, "active_page": "dashboard"},
    )


@router.get("/statistics", response_class=HTMLResponse, summary="Статистика")
def statistics(request: Request, db: DbSession) -> HTMLResponse:
    """Страница детальной статистики."""
    stats = AnalyticsService(db).general_stats(top_n=_settings.top_n)
    return templates.TemplateResponse(
        "statistics.html",
        {"request": request, "stats": stats, "active_page": "statistics"},
    )


@router.get("/charts", response_class=HTMLResponse, summary="Графики")
def charts(request: Request, db: DbSession) -> HTMLResponse:
    """Страница со сгенерированными графиками из ``reports/``."""
    reports = ReportService(db).list_reports()
    return templates.TemplateResponse(
        "charts.html",
        {"request": request, "reports": reports, "active_page": "charts"},
    )


@router.get("/vacancies", response_class=HTMLResponse, summary="Вакансии")
def vacancies(
    request: Request,
    db: DbSession,
    page: int = Query(default=1, ge=1),
    query: str | None = None,
) -> HTMLResponse:
    """Страница списка вакансий с поиском и пагинацией."""
    from app.schemas.vacancy import VacancyFilter

    filters = VacancyFilter(query=query) if query else None
    page_data = VacancyService(db).list_vacancies(filters=filters, page=page, per_page=20)
    return templates.TemplateResponse(
        "vacancies.html",
        {
            "request": request,
            "page_data": page_data,
            "query": query or "",
            "active_page": "vacancies",
        },
    )


@router.get("/companies", response_class=HTMLResponse, summary="Компании")
def companies(request: Request, db: DbSession) -> HTMLResponse:
    """Страница топа работодателей."""
    top = AnalyticsService(db).top_employers(limit=30)
    return templates.TemplateResponse(
        "companies.html",
        {"request": request, "companies": top, "active_page": "companies"},
    )


@router.get("/skills", response_class=HTMLResponse, summary="Навыки")
def skills(request: Request, db: DbSession) -> HTMLResponse:
    """Страница топа навыков и частоты технологий."""
    from app.services.skill import SkillService

    service = AnalyticsService(db)
    return templates.TemplateResponse(
        "skills.html",
        {
            "request": request,
            "skills": SkillService(db).top_skills(limit=40),
            "technologies": service.technology_frequency(),
            "active_page": "skills",
        },
    )


@router.get("/salary-analytics", response_class=HTMLResponse, summary="Зарплатная аналитика")
def salary_analytics(request: Request, db: DbSession) -> HTMLResponse:
    """Страница зарплатной аналитики по категориям."""
    analytics = AnalyticsService(db).salary_analytics()
    return templates.TemplateResponse(
        "salary.html",
        {"request": request, "analytics": analytics, "active_page": "salary"},
    )
