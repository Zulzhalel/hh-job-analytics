"""HTTP-клиент официального API HeadHunter.

Используется только публичное API (https://api.hh.ru) — никакого
HTML-парсинга. Клиент реализует пагинацию, повторы при ошибках
и вежливую задержку между запросами.
"""

import time
from typing import Any

import requests
from requests import Response, Session

from app.config.settings import Settings, get_settings
from app.core.exceptions import HHApiError, HHApiRateLimitError
from app.core.logging import get_logger

logger = get_logger(__name__)

# Коды ответов, при которых имеет смысл повторить запрос
_RETRYABLE_STATUS_CODES = {429, 500, 502, 503, 504}


class HHApiClient:
    """Клиент API HeadHunter с ретраями и автоматической пагинацией."""

    def __init__(
        self,
        settings: Settings | None = None,
        session: Session | None = None,
    ) -> None:
        """Инициализирует клиент.

        Args:
            settings: настройки приложения (по умолчанию из окружения).
            session: внешняя ``requests.Session`` (удобно для тестов).
        """
        self._settings = settings or get_settings()
        self._session = session or requests.Session()
        self._session.headers.update(
            {
                "User-Agent": self._settings.hh_user_agent,
                "Accept": "application/json",
            }
        )
        if self._settings.hh_access_token:
            self._session.headers["Authorization"] = (
                f"Bearer {self._settings.hh_access_token}"
            )

    # ------------------------------------------------------------------
    # Публичные методы API
    # ------------------------------------------------------------------

    def search_vacancies(
        self,
        text: str,
        area_id: int | None = None,
        page: int = 0,
        per_page: int | None = None,
        experience: str | None = None,
        employment: str | None = None,
        schedule: str | None = None,
        only_with_salary: bool = False,
    ) -> dict[str, Any]:
        """Выполняет поиск вакансий.

        Args:
            text: поисковый запрос.
            area_id: ID региона (по умолчанию из настроек).
            page: номер страницы (0-based).
            per_page: размер страницы (по умолчанию из настроек).
            experience: код требуемого опыта.
            employment: код типа занятости.
            schedule: код графика работы.
            only_with_salary: только вакансии с указанной зарплатой.

        Returns:
            Сырой JSON-ответ API с ключами ``items``, ``pages``, ``found``.
        """
        params: dict[str, Any] = {
            "text": text,
            "area": area_id or self._settings.hh_area_id,
            "page": page,
            "per_page": per_page or self._settings.hh_per_page,
        }
        if experience:
            params["experience"] = experience
        if employment:
            params["employment"] = employment
        if schedule:
            params["schedule"] = schedule
        if only_with_salary:
            params["only_with_salary"] = "true"
        return self._get("/vacancies", params=params)

    def get_vacancy(self, vacancy_id: int) -> dict[str, Any]:
        """Возвращает полные данные одной вакансии по её ID в HH.ru."""
        return self._get(f"/vacancies/{vacancy_id}")

    def iter_vacancies(
        self,
        text: str,
        area_id: int | None = None,
        max_pages: int | None = None,
        **filters: Any,
    ) -> tuple[list[dict[str, Any]], int]:
        """Собирает вакансии по запросу с автоматической пагинацией.

        Args:
            text: поисковый запрос.
            area_id: ID региона.
            max_pages: максимум страниц (по умолчанию из настроек).
            **filters: дополнительные фильтры поиска.

        Returns:
            Кортеж (список сырых вакансий, общее число найденных по запросу).
        """
        max_pages = max_pages or self._settings.hh_max_pages
        first_page = self.search_vacancies(text, area_id=area_id, page=0, **filters)
        total_found = int(first_page.get("found", 0))
        pages_available = int(first_page.get("pages", 0))
        pages_to_fetch = min(pages_available, max_pages)

        items: list[dict[str, Any]] = list(first_page.get("items", []))
        logger.info(
            "Запрос %r: найдено %d вакансий, страниц %d (забираем %d)",
            text,
            total_found,
            pages_available,
            pages_to_fetch,
        )

        for page in range(1, pages_to_fetch):
            time.sleep(self._settings.hh_request_delay)
            payload = self.search_vacancies(text, area_id=area_id, page=page, **filters)
            items.extend(payload.get("items", []))

        return items, total_found

    # ------------------------------------------------------------------
    # Транспорт
    # ------------------------------------------------------------------

    def _get(self, path: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        """GET-запрос с повторами при сетевых ошибках и 5xx/429.

        Raises:
            HHApiRateLimitError: лимит запросов не снялся после всех ретраев.
            HHApiError: прочие ошибки API или сети после всех ретраев.
        """
        url = f"{self._settings.hh_api_base_url}{path}"
        attempts = self._settings.hh_max_retries + 1
        last_error: Exception | None = None

        for attempt in range(1, attempts + 1):
            try:
                response = self._session.get(
                    url,
                    params=params,
                    timeout=self._settings.hh_request_timeout,
                )
            except requests.RequestException as exc:
                last_error = exc
                logger.warning(
                    "Сетевая ошибка %s %s (попытка %d/%d): %s",
                    "GET",
                    path,
                    attempt,
                    attempts,
                    exc,
                )
                self._sleep_before_retry(attempt)
                continue

            if response.status_code == 200:
                return self._decode(response, path)

            if response.status_code in _RETRYABLE_STATUS_CODES:
                logger.warning(
                    "HTTP %d от %s (попытка %d/%d)",
                    response.status_code,
                    path,
                    attempt,
                    attempts,
                )
                self._sleep_before_retry(attempt, response)
                continue

            raise HHApiError(f"HH API вернул ошибку для {path}", response.status_code)

        if isinstance(last_error, requests.RequestException):
            raise HHApiError(f"Не удалось выполнить запрос к {path}: {last_error}") from last_error
        raise HHApiRateLimitError()

    def _sleep_before_retry(self, attempt: int, response: Response | None = None) -> None:
        """Экспоненциальная пауза перед повтором запроса.

        Для 429 учитывается заголовок ``Retry-After``, если он есть.
        """
        delay = self._settings.hh_retry_backoff**attempt
        if response is not None and response.status_code == 429:
            retry_after = response.headers.get("Retry-After")
            if retry_after and retry_after.isdigit():
                delay = max(delay, float(retry_after))
        time.sleep(delay)

    @staticmethod
    def _decode(response: Response, path: str) -> dict[str, Any]:
        """Декодирует JSON-ответ, оборачивая ошибки в HHApiError."""
        try:
            payload = response.json()
        except ValueError as exc:
            raise HHApiError(f"Некорректный JSON в ответе {path}") from exc
        if not isinstance(payload, dict):
            raise HHApiError(f"Неожиданный формат ответа {path}")
        return payload
