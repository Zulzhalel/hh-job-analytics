"""Роутеры REST API."""

from fastapi import APIRouter

from app.api.routes import analytics, cities, companies, parser, salary, skills, vacancies

api_router = APIRouter(prefix="/api/v1")
api_router.include_router(vacancies.router, tags=["vacancies"])
api_router.include_router(analytics.router, tags=["analytics"])
api_router.include_router(skills.router, tags=["skills"])
api_router.include_router(companies.router, tags=["companies"])
api_router.include_router(cities.router, tags=["cities"])
api_router.include_router(salary.router, tags=["salary"])
api_router.include_router(parser.router, tags=["parser"])
