"""Нормализация сырых данных HH.ru в структуры, готовые к записи в БД."""

from datetime import datetime
from typing import Any

from app.core.exceptions import ParseError
from app.core.logging import get_logger
from app.utils.text import strip_html, truncate

logger = get_logger(__name__)

# Максимальная длина описания, сохраняемого в базу
_DESCRIPTION_MAX_LENGTH = 10_000


def normalize_vacancy(raw: dict[str, Any], search_query: str | None = None) -> dict[str, Any]:
    """Преобразует сырой JSON вакансии HH.ru в нормализованный словарь.

    Args:
        raw: элемент ``items`` из ответа ``/vacancies`` или ответ ``/vacancies/{id}``.
        search_query: поисковый запрос, по которому вакансия найдена.

    Returns:
        Словарь с ключами ``hh_id``, полями вакансии и вложенными
        ``employer_data``, ``city_data``, ``salary_data``, ``skill_names``.

    Raises:
        ParseError: если в записи отсутствует обязательный ``id``.
    """
    hh_id = raw.get("id")
    if hh_id is None:
        raise ParseError("В записи вакансии отсутствует поле 'id'")

    description = raw.get("description") or raw.get("snippet", {}).get("responsibility")
    published_at = _parse_datetime(raw.get("published_at"))

    return {
        "hh_id": int(hh_id),
        "name": str(raw.get("name", "")).strip() or "Без названия",
        "description": truncate(strip_html(description), _DESCRIPTION_MAX_LENGTH) or None,
        "alternate_url": raw.get("alternate_url"),
        "experience": _extract_name(raw.get("experience")),
        "employment": _extract_name(raw.get("employment")),
        "schedule": _extract_name(raw.get("schedule")),
        "professional_role": _extract_professional_role(raw.get("professional_roles")),
        "search_query": search_query,
        "published_at": published_at,
        "archived": bool(raw.get("archived", False)),
        "employer_data": _normalize_employer(raw.get("employer")),
        "city_data": _normalize_city(raw.get("area")),
        "salary_data": _normalize_salary(raw.get("salary")),
        "skill_names": _normalize_skills(raw.get("key_skills")),
    }


def _parse_datetime(value: str | None) -> datetime | None:
    """Парсит ISO-строку даты HH.ru в ``datetime``."""
    if not value:
        return None
    try:
        return datetime.fromisoformat(value)
    except ValueError:
        logger.debug("Не удалось распарсить дату %r", value)
        return None


def _extract_name(payload: dict[str, Any] | None) -> str | None:
    """Извлекает поле ``name`` из справочного объекта HH.ru."""
    if not payload:
        return None
    name = payload.get("name")
    return str(name).strip() if name else None


def _extract_professional_role(roles: list[dict[str, Any]] | None) -> str | None:
    """Извлекает первую профессиональную роль из списка."""
    if not roles:
        return None
    name = roles[0].get("name")
    return str(name).strip() if name else None


def _normalize_employer(payload: dict[str, Any] | None) -> dict[str, Any] | None:
    """Нормализует данные работодателя; ``None``, если нет ID."""
    if not payload or payload.get("id") is None:
        return None
    logo_urls = payload.get("logo_urls") or {}
    return {
        "hh_id": int(payload["id"]),
        "name": str(payload.get("name", "")).strip() or "Неизвестный работодатель",
        "url": payload.get("url"),
        "alternate_url": payload.get("alternate_url"),
        "logo_url": logo_urls.get("240") or logo_urls.get("90") or logo_urls.get("original"),
        "trusted": bool(payload.get("trusted", False)),
    }


def _normalize_city(payload: dict[str, Any] | None) -> dict[str, Any] | None:
    """Нормализует данные региона; ``None``, если нет ID."""
    if not payload or payload.get("id") is None:
        return None
    try:
        hh_id = int(payload["id"])
    except (TypeError, ValueError):
        return None
    return {
        "hh_id": hh_id,
        "name": str(payload.get("name", "")).strip() or "Неизвестный регион",
    }


def _normalize_salary(payload: dict[str, Any] | None) -> dict[str, Any] | None:
    """Нормализует зарплатную вилку; ``None``, если вилка не указана."""
    if not payload:
        return None
    salary_from = payload.get("from")
    salary_to = payload.get("to")
    if salary_from is None and salary_to is None:
        return None
    return {
        "salary_from": int(salary_from) if salary_from is not None else None,
        "salary_to": int(salary_to) if salary_to is not None else None,
        "currency": payload.get("currency"),
        "gross": payload.get("gross"),
    }


def _normalize_skills(payload: list[dict[str, Any]] | None) -> list[str]:
    """Извлекает и дедуплицирует названия ключевых навыков."""
    if not payload:
        return []
    names = []
    seen: set[str] = set()
    for item in payload:
        name = item.get("name")
        if not name:
            continue
        cleaned = str(name).strip()
        if cleaned and cleaned.lower() not in seen:
            seen.add(cleaned.lower())
            names.append(cleaned)
    return names
