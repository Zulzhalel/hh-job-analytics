"""Тесты сервиса вакансий."""

import pytest
from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.schemas.vacancy import VacancyFilter
from app.services.vacancy import VacancyService


class TestVacancyService:
    """Бизнес-логика выборок и удаления."""

    def test_list_vacancies_pagination(self, db_session: Session, make_vacancy) -> None:
        for _ in range(3):
            make_vacancy()
        service = VacancyService(db_session)
        page = service.list_vacancies(page=1, per_page=2)
        assert page.total == 3
        assert page.pages == 2
        assert len(page.items) == 2
        assert page.items[0].employer is not None
        assert page.items[0].salary is not None

    def test_list_with_filter(self, db_session: Session, make_vacancy) -> None:
        make_vacancy(name="Python Developer")
        make_vacancy(name="Java Developer")
        page = VacancyService(db_session).list_vacancies(filters=VacancyFilter(query="python"))
        assert page.total == 1

    def test_get_vacancy(self, db_session: Session, make_vacancy) -> None:
        vacancy = make_vacancy(skills=["Python"])
        result = VacancyService(db_session).get_vacancy(vacancy.id)
        assert result.id == vacancy.id
        assert result.skills[0].name == "Python"

    def test_get_vacancy_not_found(self, db_session: Session) -> None:
        with pytest.raises(NotFoundError):
            VacancyService(db_session).get_vacancy(9999)

    def test_delete_vacancy(self, db_session: Session, make_vacancy) -> None:
        vacancy = make_vacancy()
        VacancyService(db_session).delete_vacancy(vacancy.id)
        with pytest.raises(NotFoundError):
            VacancyService(db_session).get_vacancy(vacancy.id)

    def test_delete_vacancy_not_found(self, db_session: Session) -> None:
        with pytest.raises(NotFoundError):
            VacancyService(db_session).delete_vacancy(9999)

    def test_clear_all(self, db_session: Session, make_vacancy) -> None:
        make_vacancy()
        make_vacancy()
        deleted = VacancyService(db_session).clear_all()
        assert deleted == 2
        page = VacancyService(db_session).list_vacancies()
        assert page.total == 0
