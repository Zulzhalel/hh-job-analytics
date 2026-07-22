"""Схемы запуска и результата парсинга."""

from pydantic import BaseModel, Field


class ParseRequest(BaseModel):
    """Параметры запуска сбора вакансий."""

    queries: list[str] | None = Field(
        default=None,
        description="Поисковые запросы; если не заданы, берутся из настроек",
    )
    area_id: int | None = Field(default=None, description="ID региона HH.ru")
    per_page: int | None = Field(default=None, ge=1, le=100)
    max_pages: int | None = Field(default=None, ge=1, le=100)
    experience: str | None = Field(
        default=None,
        description="noExperience | between1And3 | between3And6 | moreThan6",
    )
    employment: str | None = Field(
        default=None, description="full | part | project | volunteer | probation"
    )
    schedule: str | None = Field(
        default=None, description="fullDay | shift | flexible | remote | flyInFlyOut"
    )
    only_with_salary: bool = False


class QueryParseResult(BaseModel):
    """Результат сбора по одному поисковому запросу."""

    query: str
    found: int = 0
    fetched: int = 0
    created: int = 0
    updated: int = 0
    errors: int = 0


class ParseResponse(BaseModel):
    """Сводный результат запуска парсера."""

    status: str = "ok"
    total_found: int = 0
    total_fetched: int = 0
    total_created: int = 0
    total_updated: int = 0
    total_errors: int = 0
    duration_seconds: float = 0.0
    results: list[QueryParseResult] = Field(default_factory=list)
