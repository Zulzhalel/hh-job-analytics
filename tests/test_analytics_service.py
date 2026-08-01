"""Тесты сервиса аналитики."""

from sqlalchemy.orm import Session

from app.services.analytics import AnalyticsService


class TestGeneralStats:
    """Общая сводка по базе."""

    def test_empty_database(self, db_session: Session) -> None:
        stats = AnalyticsService(db_session).general_stats()
        assert stats.total_vacancies == 0
        assert stats.salary.vacancies_with_salary == 0
        assert stats.technologies[0].count == 0

    def test_counts_and_tops(self, db_session: Session, make_vacancy) -> None:
        make_vacancy(skills=["Python", "Docker"])
        make_vacancy(skills=["Python"], employer_name="Яндекс", city_name="Алматы")
        stats = AnalyticsService(db_session).general_stats(top_n=5)
        assert stats.total_vacancies == 2
        assert stats.total_skills == 2
        assert stats.salary.average is not None
        assert stats.top_skills[0].name == "Python"
        assert stats.top_skills[0].count == 2
        assert len(stats.top_employers) == 2
        assert len(stats.top_cities) == 2

    def test_technology_frequency(self, db_session: Session, make_vacancy) -> None:
        make_vacancy(name="Python Backend Developer", skills=["Docker", "FastAPI"])
        stats = AnalyticsService(db_session).general_stats()
        tech_map = {t.technology: t.count for t in stats.technologies}
        assert tech_map["Python"] == 1
        assert tech_map["Docker"] == 1
        assert tech_map["FastAPI"] == 1
        assert tech_map["TensorFlow"] == 0


class TestSalaryAnalytics:
    """Зарплатная аналитика в разрезах."""

    def test_categories(self, db_session: Session, make_vacancy) -> None:
        make_vacancy(experience="Нет опыта", schedule="Удалённая работа")
        make_vacancy(
            experience="Более 6 лет",
            schedule="Полный день",
            city_name="Алматы",
            search_query="Go",
        )
        analytics = AnalyticsService(db_session).salary_analytics()
        assert analytics.overall.average is not None
        assert len(analytics.by_experience) == 2
        assert len(analytics.by_schedule) == 2
        assert len(analytics.by_city) == 2
        assert len(analytics.by_query) == 2

    def test_empty_database(self, db_session: Session) -> None:
        analytics = AnalyticsService(db_session).salary_analytics()
        assert analytics.overall.vacancies_with_salary == 0
        assert analytics.by_experience == []


class TestTopLists:
    """Топ-листы сервиса."""

    def test_top_skills_employers_cities(self, db_session: Session, make_vacancy) -> None:
        make_vacancy(skills=["Python", "Docker"], employer_name="Яндекс", city_name="Москва")
        make_vacancy(skills=["Python"], employer_name="Яндекс", city_name="Москва")
        service = AnalyticsService(db_session)
        assert service.top_skills()[0].name == "Python"
        assert service.top_employers()[0].count == 2
        assert service.top_cities()[0].name == "Москва"
