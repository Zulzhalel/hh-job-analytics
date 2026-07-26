"""Сервис аналитики: агрегаты по вакансиям и частота технологий."""

from sqlalchemy.orm import Session

from app.repositories.city import CityRepository
from app.repositories.employer import EmployerRepository
from app.repositories.skill import SkillRepository
from app.repositories.vacancy import VacancyRepository
from app.schemas.analytics import (
    GeneralStats,
    SalaryAnalytics,
    SalaryByCategory,
    SalaryStats,
    TechnologyFrequency,
    TopItem,
)
from app.utils.constants import TRACKED_TECHNOLOGIES
from app.utils.text import find_technologies


class AnalyticsService:
    """Вычисляет агрегированную статистику по собранной базе вакансий."""

    def __init__(self, session: Session) -> None:
        """Инициализирует сервис сессией SQLAlchemy."""
        self._session = session
        self._vacancies = VacancyRepository(session)
        self._employers = EmployerRepository(session)
        self._cities = CityRepository(session)
        self._skills = SkillRepository(session)

    def general_stats(self, top_n: int = 15) -> GeneralStats:
        """Общая сводка: счётчики, зарплаты, топы, частота технологий."""
        salary_raw = self._vacancies.salary_stats()
        total_vacancies = self._vacancies.count()
        return GeneralStats(
            total_vacancies=total_vacancies,
            total_employers=self._employers.count(),
            total_cities=self._cities.count(),
            total_skills=self._skills.count(),
            salary=SalaryStats(**salary_raw),
            top_employers=self._employers.top_by_vacancies(top_n),
            top_cities=self._cities.top_by_vacancies(top_n),
            top_skills=self._skills.top_by_vacancies(top_n),
            technologies=self.technology_frequency(),
        )

    def salary_analytics(self, limit: int = 15) -> SalaryAnalytics:
        """Детальная зарплатная аналитика в разрезах опыта, графика, городов."""
        from app.models.vacancy import Vacancy

        def to_categories(rows: list[dict]) -> list[SalaryByCategory]:
            return [
                SalaryByCategory(
                    category=str(row["category"]),
                    average=row["average"],
                    median=None,
                    count=row["count"],
                )
                for row in rows
            ]

        return SalaryAnalytics(
            overall=SalaryStats(**self._vacancies.salary_stats()),
            by_experience=to_categories(
                self._vacancies.salary_by_category(Vacancy.experience, limit)
            ),
            by_schedule=to_categories(self._vacancies.salary_by_category(Vacancy.schedule, limit)),
            by_city=to_categories(self._vacancies.salary_by_city(limit)),
            by_query=to_categories(self._vacancies.salary_by_category(Vacancy.search_query, limit)),
        )

    def technology_frequency(self) -> list[TechnologyFrequency]:
        """Частота упоминания отслеживаемых технологий в вакансиях.

        Поиск идёт по названию вакансии, описанию и списку ключевых навыков.
        """
        vacancies = self._vacancies.get_all_for_analytics()
        total = len(vacancies)
        counters: dict[str, int] = {tech: 0 for tech in TRACKED_TECHNOLOGIES}

        for vacancy in vacancies:
            haystack = " ".join(
                part
                for part in [
                    vacancy.name,
                    vacancy.description or "",
                    " ".join(skill.name for skill in vacancy.skills),
                ]
                if part
            )
            for tech in find_technologies(haystack):
                if tech in counters:
                    counters[tech] += 1

        result = [
            TechnologyFrequency(
                technology=tech,
                count=count,
                share=round(count / total, 4) if total else 0.0,
            )
            for tech, count in counters.items()
        ]
        result.sort(key=lambda item: item.count, reverse=True)
        return result

    def top_skills(self, limit: int = 30) -> list[TopItem]:
        """Топ навыков по количеству вакансий."""
        return self._skills.top_by_vacancies(limit)

    def top_employers(self, limit: int = 15) -> list[TopItem]:
        """Топ работодателей по количеству вакансий."""
        return self._employers.top_by_vacancies(limit)

    def top_cities(self, limit: int = 15) -> list[TopItem]:
        """Топ городов по количеству вакансий."""
        return self._cities.top_by_vacancies(limit)
