"""Эндпоинты работы с вакансиями."""

from typing import Annotated

from fastapi import APIRouter, Query, status

from app.api.deps import DbSession
from app.schemas.common import MessageResponse, PaginatedResponse
from app.schemas.vacancy import VacancyFilter, VacancyRead
from app.services.vacancy import VacancyService

router = APIRouter()


@router.get(
    "/vacancies",
    response_model=PaginatedResponse[VacancyRead],
    summary="Список вакансий с фильтрацией и пагинацией",
)
def list_vacancies(
    db: DbSession,
    page: Annotated[int, Query(ge=1)] = 1,
    per_page: Annotated[int, Query(ge=1, le=100)] = 20,
    query: str | None = None,
    city: str | None = None,
    employer: str | None = None,
    experience: str | None = None,
    employment: str | None = None,
    schedule: str | None = None,
    salary_from: Annotated[int | None, Query(ge=0)] = None,
    salary_to: Annotated[int | None, Query(ge=0)] = None,
    skill: str | None = None,
) -> PaginatedResponse[VacancyRead]:
    """Возвращает страницу вакансий, отфильтрованных по переданным параметрам."""
    filters = VacancyFilter(
        query=query,
        city=city,
        employer=employer,
        experience=experience,
        employment=employment,
        schedule=schedule,
        salary_from=salary_from,
        salary_to=salary_to,
        skill=skill,
    )
    service = VacancyService(db)
    return service.list_vacancies(filters=filters, page=page, per_page=per_page)


@router.get(
    "/vacancies/{vacancy_id}",
    response_model=VacancyRead,
    summary="Одна вакансия по ID",
)
def get_vacancy(vacancy_id: int, db: DbSession) -> VacancyRead:
    """Возвращает вакансию с работодателем, городом, зарплатой и навыками."""
    return VacancyService(db).get_vacancy(vacancy_id)


@router.delete(
    "/vacancies/{vacancy_id}",
    response_model=MessageResponse,
    summary="Удалить вакансию",
)
def delete_vacancy(vacancy_id: int, db: DbSession) -> MessageResponse:
    """Удаляет вакансию из базы данных."""
    VacancyService(db).delete_vacancy(vacancy_id)
    return MessageResponse(message=f"Vacancy {vacancy_id} deleted")


@router.delete(
    "/vacancies",
    response_model=MessageResponse,
    status_code=status.HTTP_200_OK,
    summary="Очистить базу вакансий",
)
def clear_vacancies(db: DbSession) -> MessageResponse:
    """Удаляет все вакансии (и каскадом зарплаты и связи с навыками)."""
    deleted = VacancyService(db).clear_all()
    return MessageResponse(message=f"Deleted {deleted} vacancies")
