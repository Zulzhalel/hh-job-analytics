"""Тесты сервиса парсинга (оркестрации сбора)."""

from sqlalchemy.orm import Session

from app.parser.service import ParserService
from app.repositories.employer import EmployerRepository
from app.repositories.skill import SkillRepository
from app.repositories.vacancy import VacancyRepository
from app.schemas.parse import ParseRequest
from tests.conftest import FakeHHClient


class TestParserService:
    """Сбор вакансий с сохранением в базу."""

    def test_run_creates_vacancy_with_relations(
        self, db_session: Session, raw_vacancy: dict
    ) -> None:
        client = FakeHHClient(items=[raw_vacancy])
        service = ParserService(db_session, client=client)
        result = service.run(ParseRequest(queries=["Python"]))

        assert result.total_created == 1
        assert result.total_errors == 0
        assert result.total_found == 1

        vacancy = VacancyRepository(db_session).get_by_hh_id(123456)
        assert vacancy is not None
        assert vacancy.name == "Python Developer"
        assert vacancy.employer.name == "Яндекс"
        assert vacancy.city.name == "Москва"
        assert vacancy.salary.salary_from == 150000
        assert {s.name for s in vacancy.skills} == {"Python", "FastAPI", "Docker"}

    def test_rerun_updates_instead_of_duplicating(
        self, db_session: Session, raw_vacancy: dict
    ) -> None:
        client = FakeHHClient(items=[raw_vacancy])
        service = ParserService(db_session, client=client)
        service.run(ParseRequest(queries=["Python"]))
        updated_raw = {**raw_vacancy, "name": "Python Developer (updated)"}
        client.items = [updated_raw]
        result = service.run(ParseRequest(queries=["Python"]))

        assert result.total_created == 0
        assert result.total_updated == 1
        assert VacancyRepository(db_session).count() == 1
        assert VacancyRepository(db_session).get_by_hh_id(123456).name.endswith("(updated)")

    def test_invalid_vacancy_counted_as_error(self, db_session: Session) -> None:
        client = FakeHHClient(items=[{"name": "Без id"}], found=1)
        service = ParserService(db_session, client=client)
        result = service.run(ParseRequest(queries=["Python"]))
        assert result.total_errors == 1
        assert result.total_created == 0

    def test_client_failure_tolerated(self, db_session: Session) -> None:
        class BrokenClient(FakeHHClient):
            def iter_vacancies(self, text, **kwargs):  # type: ignore[no-untyped-def]
                raise ConnectionError("network down")

        service = ParserService(db_session, client=BrokenClient(items=[]))
        result = service.run(ParseRequest(queries=["Python", "Go"]))
        assert result.total_errors == 2
        assert len(result.results) == 2

    def test_multiple_queries(self, db_session: Session, raw_vacancy: dict) -> None:
        client = FakeHHClient(items=[raw_vacancy])
        service = ParserService(db_session, client=client)
        result = service.run(ParseRequest(queries=["Python", "Backend"]))
        assert set(client.calls) == {"Python", "Backend"}
        # hh_id один и тот же — вторая выдача обновляет, а не дублирует
        assert result.total_created == 1
        assert result.total_updated == 1

    def test_duration_measured(self, db_session: Session, raw_vacancy: dict) -> None:
        client = FakeHHClient(items=[raw_vacancy])
        result = ParserService(db_session, client=client).run(ParseRequest(queries=["Python"]))
        assert result.duration_seconds >= 0

    def test_employer_and_city_reused_across_vacancies(
        self, db_session: Session, raw_vacancy: dict
    ) -> None:
        second = dict(raw_vacancy)
        second["id"] = "999999"
        second["name"] = "Django Developer"
        client = FakeHHClient(items=[raw_vacancy, second])
        ParserService(db_session, client=client).run(ParseRequest(queries=["Python"]))

        assert VacancyRepository(db_session).count() == 2
        assert EmployerRepository(db_session).count() == 1
        assert SkillRepository(db_session).count() == 3
