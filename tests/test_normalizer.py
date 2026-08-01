"""Тесты нормализации сырых данных HH.ru."""

import pytest

from app.core.exceptions import ParseError
from app.parser.normalizer import normalize_vacancy


class TestNormalizeVacancy:
    """Преобразование сырого JSON вакансии в нормализованный словарь."""

    def test_full_payload(self, raw_vacancy: dict) -> None:
        data = normalize_vacancy(raw_vacancy, search_query="Python")
        assert data["hh_id"] == 123456
        assert data["name"] == "Python Developer"
        assert data["description"] == "Ищем Python-разработчика в команду."
        assert data["experience"] == "От 1 года до 3 лет"
        assert data["employment"] == "Полная занятость"
        assert data["schedule"] == "Удалённая работа"
        assert data["professional_role"] == "Программист, разработчик"
        assert data["search_query"] == "Python"
        assert data["published_at"] is not None
        assert data["archived"] is False

    def test_nested_entities(self, raw_vacancy: dict) -> None:
        data = normalize_vacancy(raw_vacancy)
        assert data["employer_data"]["hh_id"] == 1740
        assert data["employer_data"]["name"] == "Яндекс"
        assert data["employer_data"]["logo_url"] == "https://img.hh.ru/240.png"
        assert data["city_data"] == {"hh_id": 1, "name": "Москва"}
        assert data["salary_data"] == {
            "salary_from": 150000,
            "salary_to": 250000,
            "currency": "RUR",
            "gross": True,
        }
        assert data["skill_names"] == ["Python", "FastAPI", "Docker"]

    def test_missing_id_raises(self) -> None:
        with pytest.raises(ParseError):
            normalize_vacancy({"name": "Без ID"})

    def test_snippet_fallback_for_description(self) -> None:
        raw = {
            "id": "1",
            "name": "Vacancy",
            "snippet": {"responsibility": "Писать код"},
        }
        data = normalize_vacancy(raw)
        assert data["description"] == "Писать код"

    def test_missing_optional_fields(self) -> None:
        raw = {"id": "1", "name": "Минимум"}
        data = normalize_vacancy(raw)
        assert data["description"] is None
        assert data["experience"] is None
        assert data["employer_data"] is None
        assert data["city_data"] is None
        assert data["salary_data"] is None
        assert data["skill_names"] == []
        assert data["published_at"] is None

    def test_salary_without_bounds_is_none(self) -> None:
        raw = {"id": "1", "name": "V", "salary": {"from": None, "to": None, "currency": "RUR"}}
        assert normalize_vacancy(raw)["salary_data"] is None

    def test_skill_duplicates_removed(self) -> None:
        raw = {
            "id": "1",
            "name": "V",
            "key_skills": [{"name": "Python"}, {"name": "python"}, {"name": "SQL"}],
        }
        assert normalize_vacancy(raw)["skill_names"] == ["Python", "SQL"]

    def test_invalid_date_tolerated(self) -> None:
        raw = {"id": "1", "name": "V", "published_at": "not-a-date"}
        assert normalize_vacancy(raw)["published_at"] is None

    def test_employer_without_id_ignored(self) -> None:
        raw = {"id": "1", "name": "V", "employer": {"name": "Без ID"}}
        assert normalize_vacancy(raw)["employer_data"] is None
