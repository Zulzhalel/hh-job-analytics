"""Тесты репозиториев: CRUD, upsert, агрегаты."""

from sqlalchemy.orm import Session

from app.models.vacancy import Vacancy
from app.repositories.city import CityRepository
from app.repositories.employer import EmployerRepository
from app.repositories.skill import SkillRepository
from app.repositories.vacancy import VacancyRepository
from app.schemas.vacancy import VacancyFilter


class TestCityRepository:
    """Операции над городами."""

    def test_get_or_create(self, db_session: Session) -> None:
        repo = CityRepository(db_session)
        city, created = repo.get_or_create(1, "Москва")
        assert created is True
        again, created_again = repo.get_or_create(1, "Москва")
        assert created_again is False
        assert again.id == city.id

    def test_top_by_vacancies(self, db_session: Session, make_vacancy) -> None:
        make_vacancy(city_name="Москва")
        make_vacancy(city_name="Москва")
        make_vacancy(city_name="Алматы")
        top = CityRepository(db_session).top_by_vacancies()
        assert top[0].name == "Москва"
        assert top[0].count == 2


class TestEmployerRepository:
    """Операции над работодателями."""

    def test_upsert_creates_then_updates(self, db_session: Session) -> None:
        repo = EmployerRepository(db_session)
        employer, created = repo.upsert({"hh_id": 1, "name": "Яндекс", "trusted": False})
        assert created is True
        updated, created_again = repo.upsert({"hh_id": 1, "name": "Яндекс", "trusted": True})
        assert created_again is False
        assert updated.id == employer.id
        assert updated.trusted is True

    def test_top_by_vacancies(self, db_session: Session, make_vacancy) -> None:
        make_vacancy(employer_name="Яндекс")
        top = EmployerRepository(db_session).top_by_vacancies()
        assert len(top) == 1
        assert top[0].avg_salary is not None


class TestSkillRepository:
    """Операции над навыками."""

    def test_get_or_create(self, db_session: Session) -> None:
        repo = SkillRepository(db_session)
        _, created = repo.get_or_create("Python")
        assert created is True
        _, created_again = repo.get_or_create("Python")
        assert created_again is False

    def test_top_by_vacancies(self, db_session: Session, make_vacancy) -> None:
        make_vacancy(skills=["Python", "Docker"])
        make_vacancy(skills=["Python"])
        top = SkillRepository(db_session).top_by_vacancies()
        assert top[0].name == "Python"
        assert top[0].count == 2

    def test_vacancies_with_skill_count(self, db_session: Session, make_vacancy) -> None:
        make_vacancy(skills=["Python"])
        make_vacancy(skills=["Python", "SQL"])
        assert SkillRepository(db_session).vacancies_with_skill_count() == 2


class TestVacancyRepository:
    """Операции над вакансиями."""

    def test_upsert_creates_and_updates(self, db_session: Session) -> None:
        repo = VacancyRepository(db_session)
        _, created = repo.upsert(
            {
                "hh_id": 1,
                "name": "Dev",
                "employer": None,
                "city": None,
                "skills": [],
                "salary": {"salary_from": 100, "salary_to": 200, "currency": "RUR", "gross": True},
            }
        )
        assert created is True
        vacancy, created_again = repo.upsert(
            {
                "hh_id": 1,
                "name": "Dev Updated",
                "employer": None,
                "city": None,
                "skills": [],
                "salary": {"salary_from": 150, "salary_to": 250, "currency": "RUR", "gross": True},
            }
        )
        assert created_again is False
        assert vacancy.name == "Dev Updated"
        assert vacancy.salary.salary_from == 150
        assert repo.count() == 1

    def test_get_filtered_by_query(self, db_session: Session, make_vacancy) -> None:
        make_vacancy(name="Python Developer")
        make_vacancy(name="Java Developer")
        items, total = VacancyRepository(db_session).get_filtered(
            filters=VacancyFilter(query="python")
        )
        assert total == 1
        assert items[0].name == "Python Developer"

    def test_get_filtered_by_city_and_skill(self, db_session: Session, make_vacancy) -> None:
        make_vacancy(city_name="Москва", skills=["Docker"])
        make_vacancy(city_name="Алматы", skills=["Go"])
        repo = VacancyRepository(db_session)
        _, total_city = repo.get_filtered(filters=VacancyFilter(city="Моск"))
        _, total_skill = repo.get_filtered(filters=VacancyFilter(skill="docker"))
        assert total_city == 1
        assert total_skill == 1

    def test_get_filtered_by_salary_range(self, db_session: Session, make_vacancy) -> None:
        make_vacancy()  # salary 101k-201k
        repo = VacancyRepository(db_session)
        _, total = repo.get_filtered(filters=VacancyFilter(salary_from=50_000, salary_to=150_000))
        assert total == 1
        _, total_zero = repo.get_filtered(filters=VacancyFilter(salary_from=500_000))
        assert total_zero == 0

    def test_pagination(self, db_session: Session, make_vacancy) -> None:
        for _ in range(5):
            make_vacancy()
        repo = VacancyRepository(db_session)
        page1, total = repo.get_filtered(offset=0, limit=2)
        page2, _ = repo.get_filtered(offset=2, limit=2)
        assert total == 5
        assert len(page1) == 2
        assert len(page2) == 2
        assert {v.id for v in page1}.isdisjoint({v.id for v in page2})

    def test_delete_by_id(self, db_session: Session, make_vacancy) -> None:
        vacancy = make_vacancy()
        repo = VacancyRepository(db_session)
        assert repo.delete_by_id(vacancy.id) is True
        assert repo.delete_by_id(vacancy.id) is False

    def test_clear_all_cascades(self, db_session: Session, make_vacancy) -> None:
        make_vacancy()
        repo = VacancyRepository(db_session)
        deleted = repo.clear_all()
        db_session.commit()
        assert deleted == 1
        assert repo.count() == 0
        assert db_session.query(Vacancy).count() == 0

    def test_salary_stats(self, db_session: Session, make_vacancy) -> None:
        make_vacancy(with_salary=True)
        make_vacancy(with_salary=True)
        stats = VacancyRepository(db_session).salary_stats()
        assert stats["vacancies_with_salary"] == 2
        assert stats["average"] > 0
        assert stats["median"] > 0
        assert stats["minimum"] <= stats["maximum"]

    def test_salary_by_category(self, db_session: Session, make_vacancy) -> None:
        make_vacancy(experience="Нет опыта")
        make_vacancy(experience="Более 6 лет")
        rows = VacancyRepository(db_session).salary_by_category(Vacancy.experience)
        assert len(rows) == 2
        assert all(row["average"] is not None for row in rows)

    def test_salary_by_city(self, db_session: Session, make_vacancy) -> None:
        make_vacancy(city_name="Москва")
        rows = VacancyRepository(db_session).salary_by_city()
        assert rows[0]["category"] == "Москва"

    def test_count_by_query(self, db_session: Session, make_vacancy) -> None:
        make_vacancy(search_query="Python")
        make_vacancy(search_query="Go")
        counts = VacancyRepository(db_session).count_by_query()
        assert counts == {"Python": 1, "Go": 1}
