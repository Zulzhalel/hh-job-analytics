"""Общие фикстуры тестового набора."""

import itertools
import os
from collections.abc import Callable, Iterator
from typing import Any

# Настройки окружения фиксируются до импорта модулей приложения,
# чтобы lru_cache настроек подхватил тестовые значения.
os.environ.setdefault("DATABASE_URL", "sqlite://")
os.environ.setdefault("DEBUG", "false")
os.environ.setdefault("REPORTS_DIR", "test_reports")
os.environ.setdefault("EXPORTS_DIR", "test_exports")
# Без ANSI-цветов Rich в выводе CLI — иначе ломаются assert'ы по подстроке
os.environ["NO_COLOR"] = "1"

# Импорты ниже намеренно идут после настройки окружения (noqa: E402)
import pytest  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import Session, sessionmaker  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402

from app.database.base import Base  # noqa: E402
from app.models.city import City  # noqa: E402
from app.models.employer import Employer  # noqa: E402
from app.models.salary import Salary  # noqa: E402
from app.models.skill import Skill  # noqa: E402
from app.models.vacancy import Vacancy  # noqa: E402


@pytest.fixture()
def db_session() -> Iterator[Session]:
    """Изолированная in-memory SQLite сессия с полной схемой БД."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    testing_session = sessionmaker(bind=engine, expire_on_commit=False)
    session = testing_session()
    yield session
    session.close()
    Base.metadata.drop_all(engine)
    engine.dispose()


@pytest.fixture()
def raw_vacancy() -> dict[str, Any]:
    """Сырой ответ API HH.ru для одной вакансии."""
    return {
        "id": "123456",
        "name": "Python Developer",
        "description": "<p>Ищем <b>Python</b>-разработчика в команду.</p>",
        "alternate_url": "https://hh.ru/vacancy/123456",
        "experience": {"id": "between1And3", "name": "От 1 года до 3 лет"},
        "employment": {"id": "full", "name": "Полная занятость"},
        "schedule": {"id": "remote", "name": "Удалённая работа"},
        "professional_roles": [{"id": "96", "name": "Программист, разработчик"}],
        "published_at": "2026-07-01T12:00:00+0300",
        "archived": False,
        "employer": {
            "id": "1740",
            "name": "Яндекс",
            "url": "https://api.hh.ru/employers/1740",
            "alternate_url": "https://hh.ru/employer/1740",
            "logo_urls": {"90": "https://img.hh.ru/90.png", "240": "https://img.hh.ru/240.png"},
            "trusted": True,
        },
        "area": {"id": "1", "name": "Москва"},
        "salary": {"from": 150000, "to": 250000, "currency": "RUR", "gross": True},
        "key_skills": [{"name": "Python"}, {"name": "FastAPI"}, {"name": "Docker"}],
    }


@pytest.fixture()
def make_vacancy(db_session: Session) -> Callable[..., Vacancy]:
    """Фабрика вакансий в базе с разумными дефолтами и переопределениями."""
    counter = itertools.count(1)

    def factory(
        *,
        with_salary: bool = True,
        skills: list[str] | None = None,
        employer_name: str = "Тестовая компания",
        city_name: str = "Москва",
        **overrides: Any,
    ) -> Vacancy:
        index = next(counter)
        # Города, работодатели и навыки дедуплицируются по имени,
        # как это делает парсер в проде (get-or-create).
        employer = db_session.query(Employer).filter_by(name=employer_name).first()
        if employer is None:
            employer = Employer(hh_id=10_000 + index, name=employer_name)
        city = db_session.query(City).filter_by(name=city_name).first()
        if city is None:
            city = City(hh_id=20_000 + index, name=city_name)
        skill_objs = []
        for name in skills or ["Python", "SQL"]:
            existing = db_session.query(Skill).filter_by(name=name).first()
            skill_objs.append(existing if existing is not None else Skill(name=name))
        vacancy = Vacancy(
            hh_id=30_000 + index,
            name=overrides.pop("name", f"Вакансия {index}"),
            description=overrides.pop("description", "Описание"),
            experience=overrides.pop("experience", "От 1 года до 3 лет"),
            employment=overrides.pop("employment", "Полная занятость"),
            schedule=overrides.pop("schedule", "Удалённая работа"),
            search_query=overrides.pop("search_query", "Python"),
            employer=employer,
            city=city,
            skills=skill_objs,
            **overrides,
        )
        if with_salary:
            vacancy.salary = Salary(
                salary_from=100_000 + index * 1000,
                salary_to=200_000 + index * 1000,
                currency="RUR",
                gross=True,
            )
        db_session.add(vacancy)
        db_session.commit()
        return vacancy

    return factory


@pytest.fixture()
def api_client(
    db_session: Session,
    monkeypatch: pytest.MonkeyPatch,
) -> Iterator[Any]:
    """FastAPI TestClient, привязанный к тестовой сессии БД.

    Патчит ``SessionLocal`` во всех модулях, импортировавших его по значению
    (API deps и CLI), чтобы и веб-, и консольные команды работали
    с тестовой in-memory базой.
    """
    testing_session = sessionmaker(bind=db_session.get_bind(), expire_on_commit=False)
    monkeypatch.setattr("app.database.session.SessionLocal", testing_session)
    monkeypatch.setattr("app.api.deps.SessionLocal", testing_session)
    monkeypatch.setattr("app.cli.main.SessionLocal", testing_session)

    from fastapi.testclient import TestClient

    from app.main import app

    with TestClient(app) as test_client:
        yield test_client


class FakeHHClient:
    """Подмена клиента HH API для тестов сервиса парсинга."""

    def __init__(self, items: list[dict[str, Any]], found: int | None = None) -> None:
        self.items = items
        self.found = found if found is not None else len(items)
        self.calls: list[str] = []

    def iter_vacancies(self, text: str, **kwargs: Any) -> tuple[list[dict[str, Any]], int]:
        """Возвращает заранее заготовленные вакансии."""
        self.calls.append(text)
        return list(self.items), self.found


@pytest.fixture()
def fake_hh_client(raw_vacancy: dict[str, Any]) -> FakeHHClient:
    """Фейковый клиент с одной валидной вакансией."""
    return FakeHHClient(items=[raw_vacancy])
