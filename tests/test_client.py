"""Тесты HTTP-клиента API HH.ru с моком транспорта (responses)."""

import pytest
import responses as responses_lib

from app.core.exceptions import HHApiError, HHApiRateLimitError
from app.parser.client import HHApiClient

BASE = "https://api.hh.ru"


@pytest.fixture()
def client() -> HHApiClient:
    """Клиент с быстрыми ретраями для тестов."""
    from app.config.settings import Settings

    settings = Settings(
        hh_max_retries=1,
        hh_retry_backoff=0.01,
        hh_request_delay=0.0,
    )
    return HHApiClient(settings=settings)


@responses_lib.activate
def test_search_vacancies_success(client: HHApiClient) -> None:
    """Успешный поиск возвращает JSON ответа."""
    responses_lib.add(
        responses_lib.GET,
        f"{BASE}/vacancies",
        json={"items": [{"id": "1"}], "pages": 1, "found": 1},
        status=200,
    )
    payload = client.search_vacancies("Python", area_id=1)
    assert payload["found"] == 1
    assert payload["items"][0]["id"] == "1"


@responses_lib.activate
def test_get_vacancy_success(client: HHApiClient) -> None:
    """Получение одной вакансии по ID."""
    responses_lib.add(
        responses_lib.GET,
        f"{BASE}/vacancies/42",
        json={"id": "42", "name": "Dev"},
        status=200,
    )
    assert client.get_vacancy(42)["name"] == "Dev"


@responses_lib.activate
def test_retries_on_500(client: HHApiClient) -> None:
    """При 5xx клиент повторяет запрос и в итоге успевает."""
    responses_lib.add(responses_lib.GET, f"{BASE}/vacancies", json={}, status=500)
    responses_lib.add(
        responses_lib.GET,
        f"{BASE}/vacancies",
        json={"items": [], "pages": 0, "found": 0},
        status=200,
    )
    payload = client.search_vacancies("Python")
    assert payload["found"] == 0
    assert len(responses_lib.calls) == 2


@responses_lib.activate
def test_rate_limit_raises_after_retries(client: HHApiClient) -> None:
    """Устойчивый 429 завершается HHApiRateLimitError."""
    for _ in range(2):
        responses_lib.add(
            responses_lib.GET,
            f"{BASE}/vacancies",
            json={"description": "captcha"},
            status=429,
        )
    with pytest.raises(HHApiRateLimitError):
        client.search_vacancies("Python")


@responses_lib.activate
def test_client_error_raises_immediately(client: HHApiClient) -> None:
    """4xx (кроме 429) не ретраится."""
    responses_lib.add(responses_lib.GET, f"{BASE}/vacancies", json={}, status=403)
    with pytest.raises(HHApiError) as exc_info:
        client.search_vacancies("Python")
    assert exc_info.value.status_code == 403
    assert len(responses_lib.calls) == 1


@responses_lib.activate
def test_iter_vacancies_paginates(client: HHApiClient) -> None:
    """Пагинация собирает все страницы до max_pages."""
    for page in range(2):
        responses_lib.add(
            responses_lib.GET,
            f"{BASE}/vacancies",
            json={
                "items": [{"id": str(page)}],
                "pages": 2,
                "found": 2,
            },
            status=200,
        )
    items, found = client.iter_vacancies("Python", max_pages=5)
    assert found == 2
    assert len(items) == 2


@responses_lib.activate
def test_iter_vacancies_respects_max_pages(client: HHApiClient) -> None:
    """Лимит max_pages обрезает глубокую пагинацию."""
    responses_lib.add(
        responses_lib.GET,
        f"{BASE}/vacancies",
        json={"items": [{"id": "1"}], "pages": 99, "found": 9900},
        status=200,
    )
    items, _ = client.iter_vacancies("Python", max_pages=1)
    assert len(items) == 1
    assert len(responses_lib.calls) == 1


@responses_lib.activate
def test_invalid_json_raises(client: HHApiClient) -> None:
    """Битый JSON превращается в HHApiError."""
    responses_lib.add(
        responses_lib.GET,
        f"{BASE}/vacancies",
        body="<html>oops</html>",
        status=200,
        content_type="text/html",
    )
    with pytest.raises(HHApiError):
        client.search_vacancies("Python")
