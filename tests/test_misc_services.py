"""Тесты мелких сервисов: навыки, работодатели, города."""

import pytest
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.services.city import CityService
from app.services.employer import EmployerService
from app.services.skill import SkillService


class TestSkillService:
    """Выборки навыков."""

    def test_top_skills_with_share(self, db_session: Session, make_vacancy) -> None:
        make_vacancy(skills=["Python", "Docker"])
        make_vacancy(skills=["Python"])
        top = SkillService(db_session).top_skills()
        assert top[0].name == "Python"
        assert top[0].vacancies_count == 2
        assert top[0].demand_share == 1.0
        assert top[0].id > 0

    def test_list_skills(self, db_session: Session, make_vacancy) -> None:
        make_vacancy(skills=["Python", "Docker"])
        skills = SkillService(db_session).list_skills()
        assert len(skills) == 2

    def test_empty_database(self, db_session: Session) -> None:
        assert SkillService(db_session).top_skills() == []


class TestEmployerService:
    """Выборки работодателей."""

    def test_top_employers(self, db_session: Session, make_vacancy) -> None:
        make_vacancy(employer_name="Яндекс")
        top = EmployerService(db_session).top_employers()
        assert top[0].vacancies_count == 1
        assert top[0].avg_salary is not None
        assert top[0].hh_id > 0

    def test_get_employer(self, db_session: Session, make_vacancy) -> None:
        vacancy = make_vacancy()
        employer = EmployerService(db_session).get_employer(vacancy.employer.id)
        assert employer.name.startswith("Тестовая компания")

    def test_get_employer_not_found(self, db_session: Session) -> None:
        with pytest.raises(NotFoundError):
            EmployerService(db_session).get_employer(9999)

    def test_list_employers(self, db_session: Session, make_vacancy) -> None:
        make_vacancy()
        assert len(EmployerService(db_session).list_employers()) == 1


class TestCityService:
    """Выборки городов."""

    def test_top_cities(self, db_session: Session, make_vacancy) -> None:
        make_vacancy(city_name="Москва")
        top = CityService(db_session).top_cities()
        assert top[0].name == "Москва"
        assert top[0].count == 1

    def test_list_cities(self, db_session: Session, make_vacancy) -> None:
        make_vacancy()
        assert len(CityService(db_session).list_cities()) == 1
