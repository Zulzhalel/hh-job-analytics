"""Интеграционные тесты REST API."""

from typing import Any

import pytest


@pytest.fixture()
def seeded_client(api_client: Any, make_vacancy) -> Any:
    """API-клиент с двумя вакансиями в базе."""
    make_vacancy(name="Python Developer", skills=["Python", "Docker"])
    make_vacancy(
        name="Go Developer",
        skills=["Kubernetes"],
        city_name="Алматы",
        employer_name="Kaspi",
    )
    return api_client


class TestVacanciesEndpoints:
    """GET/DELETE /api/v1/vacancies."""

    def test_list_vacancies(self, seeded_client: Any) -> None:
        response = seeded_client.get("/api/v1/vacancies")
        assert response.status_code == 200
        payload = response.json()
        assert payload["total"] == 2
        assert payload["page"] == 1
        assert len(payload["items"]) == 2
        item = payload["items"][0]
        assert "employer" in item
        assert "salary" in item
        assert "skills" in item

    def test_list_vacancies_filter(self, seeded_client: Any) -> None:
        response = seeded_client.get("/api/v1/vacancies", params={"query": "python"})
        assert response.json()["total"] == 1

    def test_list_vacancies_pagination(self, seeded_client: Any) -> None:
        response = seeded_client.get("/api/v1/vacancies", params={"per_page": 1, "page": 2})
        payload = response.json()
        assert payload["pages"] == 2
        assert len(payload["items"]) == 1

    def test_get_vacancy(self, seeded_client: Any) -> None:
        first = seeded_client.get("/api/v1/vacancies").json()["items"][0]
        response = seeded_client.get(f"/api/v1/vacancies/{first['id']}")
        assert response.status_code == 200
        assert response.json()["id"] == first["id"]

    def test_get_vacancy_404(self, seeded_client: Any) -> None:
        response = seeded_client.get("/api/v1/vacancies/999999")
        assert response.status_code == 404
        assert "detail" in response.json()

    def test_delete_vacancy(self, seeded_client: Any) -> None:
        first = seeded_client.get("/api/v1/vacancies").json()["items"][0]
        response = seeded_client.delete(f"/api/v1/vacancies/{first['id']}")
        assert response.status_code == 200
        assert seeded_client.get("/api/v1/vacancies").json()["total"] == 1

    def test_delete_vacancy_404(self, seeded_client: Any) -> None:
        assert seeded_client.delete("/api/v1/vacancies/999999").status_code == 404

    def test_clear_vacancies(self, seeded_client: Any) -> None:
        response = seeded_client.delete("/api/v1/vacancies")
        assert response.status_code == 200
        assert seeded_client.get("/api/v1/vacancies").json()["total"] == 0

    def test_validation_error(self, seeded_client: Any) -> None:
        response = seeded_client.get("/api/v1/vacancies", params={"per_page": 0})
        assert response.status_code == 422


class TestAnalyticsEndpoints:
    """Эндпоинты аналитики."""

    def test_analytics(self, seeded_client: Any) -> None:
        response = seeded_client.get("/api/v1/analytics")
        assert response.status_code == 200
        payload = response.json()
        assert payload["total_vacancies"] == 2
        assert payload["salary"]["average"] is not None
        assert len(payload["technologies"]) > 0

    def test_salary_analytics(self, seeded_client: Any) -> None:
        response = seeded_client.get("/api/v1/analytics/salary")
        assert response.status_code == 200
        payload = response.json()
        assert payload["overall"]["average"] is not None
        assert len(payload["by_city"]) == 2

    def test_skills(self, seeded_client: Any) -> None:
        response = seeded_client.get("/api/v1/skills")
        assert response.status_code == 200
        skills = response.json()
        assert skills[0]["name"] in {"Python", "Docker", "Kubernetes"}
        assert "demand_share" in skills[0]

    def test_companies(self, seeded_client: Any) -> None:
        response = seeded_client.get("/api/v1/companies")
        assert response.status_code == 200
        assert len(response.json()) == 2

    def test_cities(self, seeded_client: Any) -> None:
        response = seeded_client.get("/api/v1/cities")
        assert response.status_code == 200
        cities = response.json()
        assert any(c["name"] == "Алматы" for c in cities)

    def test_salary(self, seeded_client: Any) -> None:
        response = seeded_client.get("/api/v1/salary")
        assert response.status_code == 200
        assert response.json()["median"] is not None


class TestParseEndpoint:
    """POST /api/v1/parse с подменённым клиентом API."""

    def test_parse(self, api_client: Any, raw_vacancy: dict, monkeypatch) -> None:
        from tests.conftest import FakeHHClient

        fake = FakeHHClient(items=[raw_vacancy])
        monkeypatch.setattr(
            "app.parser.service.HHApiClient",
            lambda *args, **kwargs: fake,
        )
        response = api_client.post("/api/v1/parse", json={"queries": ["Python"]})
        assert response.status_code == 200
        payload = response.json()
        assert payload["total_created"] == 1
        assert payload["results"][0]["query"] == "Python"

        vacancies = api_client.get("/api/v1/vacancies").json()
        assert vacancies["total"] == 1

    def test_parse_empty_body_uses_defaults(self, api_client: Any, monkeypatch) -> None:
        from tests.conftest import FakeHHClient

        fake = FakeHHClient(items=[])
        monkeypatch.setattr(
            "app.parser.service.HHApiClient",
            lambda *args, **kwargs: fake,
        )
        response = api_client.post("/api/v1/parse")
        assert response.status_code == 200


class TestWebPages:
    """HTML-страницы дашборда."""

    @pytest.mark.parametrize(
        "path",
        ["/", "/statistics", "/charts", "/vacancies", "/companies", "/skills", "/salary-analytics"],
    )
    def test_pages_render(self, seeded_client: Any, path: str) -> None:
        response = seeded_client.get(path)
        assert response.status_code == 200
        assert "text/html" in response.headers["content-type"]

    def test_docs_available(self, seeded_client: Any) -> None:
        assert seeded_client.get("/docs").status_code == 200
        assert seeded_client.get("/openapi.json").status_code == 200
