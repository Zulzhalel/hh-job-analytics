"""Сервис сбора вакансий: оркестрация клиента, нормализации и репозиториев."""

import time
from typing import Any

from sqlalchemy.orm import Session

from app.config.settings import Settings, get_settings
from app.core.exceptions import ParseError
from app.core.logging import get_logger
from app.parser.client import HHApiClient
from app.parser.normalizer import normalize_vacancy
from app.repositories.city import CityRepository
from app.repositories.employer import EmployerRepository
from app.repositories.skill import SkillRepository
from app.repositories.vacancy import VacancyRepository
from app.schemas.parse import ParseRequest, ParseResponse, QueryParseResult

logger = get_logger(__name__)


class ParserService:
    """Собирает вакансии из API HH.ru и сохраняет их в базу данных.

    Защита от дублей реализована через ``upsert`` по ``hh_id`` —
    повторный сбор обновляет существующие записи, а не создаёт новые.
    """

    def __init__(
        self,
        session: Session,
        client: HHApiClient | None = None,
        settings: Settings | None = None,
    ) -> None:
        """Инициализирует сервис сессией БД и клиентом API.

        Args:
            session: сессия SQLAlchemy.
            client: клиент HH API (по умолчанию создаётся автоматически).
            settings: настройки приложения.
        """
        self._settings = settings or get_settings()
        self._client = client or HHApiClient(settings=self._settings)
        self._vacancies = VacancyRepository(session)
        self._employers = EmployerRepository(session)
        self._cities = CityRepository(session)
        self._skills = SkillRepository(session)

    def run(self, request: ParseRequest | None = None) -> ParseResponse:
        """Запускает сбор вакансий по списку поисковых запросов.

        Args:
            request: параметры сбора; при ``None`` используются настройки.

        Returns:
            Сводный результат по всем запросам.
        """
        request = request or ParseRequest()
        queries = request.queries or self._settings.search_queries
        started_at = time.perf_counter()

        response = ParseResponse()
        for query in queries:
            result = self._run_single_query(query, request)
            response.results.append(result)
            response.total_found += result.found
            response.total_fetched += result.fetched
            response.total_created += result.created
            response.total_updated += result.updated
            response.total_errors += result.errors

        response.duration_seconds = round(time.perf_counter() - started_at, 2)
        logger.info(
            "Сбор завершён за %.2f c: создано %d, обновлено %d, ошибок %d",
            response.duration_seconds,
            response.total_created,
            response.total_updated,
            response.total_errors,
        )
        return response

    def _run_single_query(self, query: str, request: ParseRequest) -> QueryParseResult:
        """Собирает и сохраняет вакансии по одному поисковому запросу."""
        result = QueryParseResult(query=query)
        try:
            raw_items, found = self._client.iter_vacancies(
                text=query,
                area_id=request.area_id,
                per_page=request.per_page,
                max_pages=request.max_pages,
                experience=request.experience,
                employment=request.employment,
                schedule=request.schedule,
                only_with_salary=request.only_with_salary,
            )
        except Exception as exc:
            logger.error("Ошибка сбора по запросу %r: %s", query, exc)
            result.errors += 1
            return result

        result.found = found
        result.fetched = len(raw_items)

        for raw in raw_items:
            try:
                created = self._save_vacancy(raw, query)
            except (ParseError, ValueError, TypeError) as exc:
                result.errors += 1
                logger.warning(
                    "Пропуск вакансии id=%s по запросу %r: %s",
                    raw.get("id"),
                    query,
                    exc,
                )
                continue
            if created:
                result.created += 1
            else:
                result.updated += 1

        self._vacancies.session.commit()
        logger.info(
            "Запрос %r: создано %d, обновлено %d, ошибок %d",
            query,
            result.created,
            result.updated,
            result.errors,
        )
        return result

    def _save_vacancy(self, raw: dict[str, Any], query: str) -> bool:
        """Нормализует и сохраняет одну вакансию со связями.

        Returns:
            ``True``, если вакансия создана, ``False`` — обновлена.
        """
        normalized = normalize_vacancy(raw, search_query=query)

        employer = None
        employer_data = normalized.pop("employer_data")
        if employer_data:
            employer, _ = self._employers.upsert(employer_data)

        city = None
        city_data = normalized.pop("city_data")
        if city_data:
            city, _ = self._cities.get_or_create(city_data["hh_id"], city_data["name"])

        skills = [self._skills.get_or_create(name)[0] for name in normalized.pop("skill_names", [])]

        salary_data = normalized.pop("salary_data")

        _, created = self._vacancies.upsert(
            {
                **normalized,
                "employer": employer,
                "city": city,
                "skills": skills,
                "salary": salary_data,
            }
        )
        return created
