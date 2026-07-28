"""Построение аналитических датасетов из базы вакансий с помощью pandas."""

import pandas as pd
from sqlalchemy.orm import Session

from app.repositories.vacancy import VacancyRepository


class AnalyticsDatasetBuilder:
    """Преобразует вакансии из БД в ``pandas.DataFrame`` для анализа."""

    def __init__(self, session: Session) -> None:
        """Инициализирует билдер сессией SQLAlchemy."""
        self._repo = VacancyRepository(session)

    def build(self) -> pd.DataFrame:
        """Собирает вакансии в датасет с вычисляемыми колонками.

        Returns:
            DataFrame с колонками вакансии, ``salary_avg`` (среднее вилки)
            и ``skill_list`` (список навыков); пустой DataFrame, если база пуста.
        """
        vacancies = self._repo.get_all_for_analytics()
        if not vacancies:
            return pd.DataFrame(
                columns=[
                    "name",
                    "employer",
                    "city",
                    "salary_avg",
                    "experience",
                    "schedule",
                    "employment",
                    "search_query",
                    "skill_list",
                    "published_at",
                ]
            )

        rows = []
        for vacancy in vacancies:
            salary = vacancy.salary
            salary_avg = salary.average if salary else None
            rows.append(
                {
                    "name": vacancy.name,
                    "employer": vacancy.employer.name if vacancy.employer else None,
                    "city": vacancy.city.name if vacancy.city else None,
                    "salary_avg": salary_avg,
                    "experience": vacancy.experience or "Не указан",
                    "schedule": vacancy.schedule or "Не указан",
                    "employment": vacancy.employment or "Не указан",
                    "search_query": vacancy.search_query or "Прочее",
                    "skill_list": [skill.name for skill in vacancy.skills],
                    "published_at": vacancy.published_at,
                }
            )

        df = pd.DataFrame(rows)
        df["salary_avg"] = pd.to_numeric(df["salary_avg"], errors="coerce")
        df["published_at"] = pd.to_datetime(df["published_at"], errors="coerce", utc=True)
        return df

    def salary_summary(self) -> pd.DataFrame:
        """Описательная статистика зарплат (count, mean, median, min, max)."""
        df = self.build()
        salaries = df["salary_avg"].dropna()
        if salaries.empty:
            return pd.DataFrame(
                {"metric": ["count", "mean", "median", "min", "max"], "value": [0] * 5}
            )
        return pd.DataFrame(
            {
                "metric": ["count", "mean", "median", "min", "max"],
                "value": [
                    float(salaries.count()),
                    float(salaries.mean()),
                    float(salaries.median()),
                    float(salaries.min()),
                    float(salaries.max()),
                ],
            }
        )
