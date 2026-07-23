"""Репозиторий вакансий."""

from typing import Any

from sqlalchemy import delete, func, select
from sqlalchemy.orm import Session, joinedload

from app.models.city import City
from app.models.employer import Employer
from app.models.salary import Salary
from app.models.skill import Skill
from app.models.vacancy import Vacancy
from app.repositories.base import BaseRepository
from app.schemas.vacancy import VacancyFilter


class VacancyRepository(BaseRepository[Vacancy]):
    """Операции над вакансиями: выборки, фильтрация, upsert, агрегаты."""

    model = Vacancy

    def __init__(self, session: Session) -> None:
        """Инициализирует репозиторий сессией SQLAlchemy."""
        super().__init__(session)

    # ------------------------------------------------------------------
    # Выборки
    # ------------------------------------------------------------------

    def get_by_hh_id(self, hh_id: int) -> Vacancy | None:
        """Возвращает вакансию по её ID в HH.ru."""
        stmt = select(Vacancy).where(Vacancy.hh_id == hh_id)
        return self.session.scalars(stmt).first()

    def get_detailed(self, vacancy_id: int) -> Vacancy | None:
        """Возвращает вакансию с подгруженными связанными сущностями."""
        stmt = (
            select(Vacancy)
            .options(
                joinedload(Vacancy.employer),
                joinedload(Vacancy.city),
                joinedload(Vacancy.salary),
                joinedload(Vacancy.skills),
            )
            .where(Vacancy.id == vacancy_id)
        )
        return self.session.scalars(stmt).unique().first()

    def get_filtered(
        self,
        filters: VacancyFilter | None = None,
        offset: int = 0,
        limit: int = 20,
    ) -> tuple[list[Vacancy], int]:
        """Возвращает страницу вакансий по фильтрам и общее их количество.

        Args:
            filters: набор фильтров; ``None`` — без фильтрации.
            offset: смещение выборки.
            limit: размер страницы.

        Returns:
            Кортеж (список вакансий, общее количество под фильтры).
        """
        stmt = select(Vacancy).options(
            joinedload(Vacancy.employer),
            joinedload(Vacancy.city),
            joinedload(Vacancy.salary),
            joinedload(Vacancy.skills),
        )
        count_stmt = select(func.count()).select_from(Vacancy)

        if filters is not None:
            conditions = self._build_conditions(filters)
            for condition in conditions:
                stmt = stmt.where(condition)
                count_stmt = count_stmt.where(condition)

        total = int(self.session.scalar(count_stmt) or 0)
        stmt = (
            stmt.order_by(Vacancy.published_at.desc().nulls_last(), Vacancy.id.desc())
            .offset(offset)
            .limit(limit)
        )
        items = list(self.session.scalars(stmt).unique().all())
        return items, total

    def get_all_for_analytics(self) -> list[Vacancy]:
        """Возвращает все вакансии со связями для аналитики."""
        stmt = select(Vacancy).options(
            joinedload(Vacancy.employer),
            joinedload(Vacancy.city),
            joinedload(Vacancy.salary),
            joinedload(Vacancy.skills),
        )
        return list(self.session.scalars(stmt).unique().all())

    # ------------------------------------------------------------------
    # Запись
    # ------------------------------------------------------------------

    def upsert(self, data: dict[str, Any]) -> tuple[Vacancy, bool]:
        """Создаёт или обновляет вакансию по ``hh_id`` (защита от дублей).

        Ожидает в ``data`` предрешённые объекты ``employer``, ``city``
        и списки ``skills`` / данные ``salary``.

        Args:
            data: нормализованные данные вакансии.

        Returns:
            Кортеж (вакансия, была ли создана).
        """
        hh_id = int(data.pop("hh_id"))
        skills: list[Skill] = data.pop("skills", [])
        salary_data: dict[str, Any] | None = data.pop("salary", None)

        vacancy = self.get_by_hh_id(hh_id)
        created = vacancy is None
        if vacancy is None:
            vacancy = Vacancy(hh_id=hh_id, **data)
            self.add(vacancy)
        else:
            for key, value in data.items():
                setattr(vacancy, key, value)
            self.session.flush()

        vacancy.skills = skills

        if salary_data is not None:
            if vacancy.salary is None:
                vacancy.salary = Salary(**salary_data)
            else:
                for key, value in salary_data.items():
                    setattr(vacancy.salary, key, value)

        self.session.flush()
        return vacancy, created

    def delete_by_id(self, vacancy_id: int) -> bool:
        """Удаляет вакансию по первичному ключу.

        Returns:
            ``True``, если запись существовала и была удалена.
        """
        vacancy = self.get(vacancy_id)
        if vacancy is None:
            return False
        self.delete(vacancy)
        return True

    def clear_all(self) -> int:
        """Удаляет все вакансии (и каскадом их зарплаты и связи).

        Returns:
            Количество удалённых записей.
        """
        count = self.count()
        self.session.execute(delete(vacancy_skills_table()))
        self.session.execute(delete(Salary))
        self.session.execute(delete(Vacancy))
        self.session.flush()
        return count

    # ------------------------------------------------------------------
    # Агрегаты для аналитики
    # ------------------------------------------------------------------

    def salary_stats(self) -> dict[str, Any]:
        """Базовая статистика зарплат (средняя, медиана, min, max)."""
        salary_avg = (Salary.salary_from + Salary.salary_to) / 2
        stmt = select(
            func.avg(salary_avg).label("average"),
            func.min(salary_avg).label("minimum"),
            func.max(salary_avg).label("maximum"),
            func.count(Salary.id).label("with_salary"),
        ).select_from(Salary)
        row = self.session.execute(stmt).one()
        averages = self._all_salary_averages()
        median = None
        if averages:
            sorted_values = sorted(averages)
            middle = len(sorted_values) // 2
            if len(sorted_values) % 2:
                median = sorted_values[middle]
            else:
                median = (sorted_values[middle - 1] + sorted_values[middle]) / 2
        return {
            "average": float(row.average) if row.average is not None else None,
            "median": float(median) if median is not None else None,
            "minimum": float(row.minimum) if row.minimum is not None else None,
            "maximum": float(row.maximum) if row.maximum is not None else None,
            "vacancies_with_salary": int(row.with_salary),
        }

    def salary_by_category(self, column: Any, limit: int = 15) -> list[dict[str, Any]]:
        """Статистика зарплат в разрезе текстовой категории вакансии."""
        salary_avg = (Salary.salary_from + Salary.salary_to) / 2
        stmt = (
            select(
                column.label("category"),
                func.avg(salary_avg).label("average"),
                func.count(Vacancy.id).label("cnt"),
            )
            .join(Salary, Salary.vacancy_id == Vacancy.id)
            .where(column.is_not(None))
            .group_by(column)
            .order_by(func.avg(salary_avg).desc())
            .limit(limit)
        )
        rows = self.session.execute(stmt).all()
        return [
            {
                "category": row.category,
                "average": float(row.average) if row.average is not None else None,
                "count": int(row.cnt),
            }
            for row in rows
        ]

    def salary_by_city(self, limit: int = 15) -> list[dict[str, Any]]:
        """Статистика зарплат в разрезе городов."""
        salary_avg = (Salary.salary_from + Salary.salary_to) / 2
        stmt = (
            select(
                City.name.label("category"),
                func.avg(salary_avg).label("average"),
                func.count(Vacancy.id).label("cnt"),
            )
            .join(Vacancy, Vacancy.city_id == City.id)
            .join(Salary, Salary.vacancy_id == Vacancy.id)
            .group_by(City.id)
            .order_by(func.avg(salary_avg).desc())
            .limit(limit)
        )
        rows = self.session.execute(stmt).all()
        return [
            {
                "category": row.category,
                "average": float(row.average) if row.average is not None else None,
                "count": int(row.cnt),
            }
            for row in rows
        ]

    def count_by_query(self) -> dict[str, int]:
        """Количество вакансий по каждому поисковому запросу."""
        stmt = (
            select(Vacancy.search_query, func.count(Vacancy.id))
            .where(Vacancy.search_query.is_not(None))
            .group_by(Vacancy.search_query)
        )
        rows = self.session.execute(stmt).all()
        return {str(row[0]): int(row[1]) for row in rows}

    # ------------------------------------------------------------------
    # Внутренние helpers
    # ------------------------------------------------------------------

    def _build_conditions(self, filters: VacancyFilter) -> list[Any]:
        """Строит список SQLAlchemy-условий из фильтров.

        Замечание по регистру: ``ilike`` регистронезависим для ASCII
        в любой СУБД; кириллица становится регистронезависимой
        на PostgreSQL (рекомендуемая production-БД), в SQLite же
        регистронезависимый поиск по кириллице недоступен
        на уровне SQL (ограничение движка).
        """
        conditions: list[Any] = []
        if filters.query:
            conditions.append(Vacancy.name.ilike(f"%{filters.query}%"))
        if filters.city:
            conditions.append(Vacancy.city.has(City.name.ilike(f"%{filters.city}%")))
        if filters.employer:
            conditions.append(Vacancy.employer.has(Employer.name.ilike(f"%{filters.employer}%")))
        if filters.experience:
            conditions.append(Vacancy.experience == filters.experience)
        if filters.employment:
            conditions.append(Vacancy.employment == filters.employment)
        if filters.schedule:
            conditions.append(Vacancy.schedule == filters.schedule)
        if filters.salary_from is not None:
            conditions.append(Vacancy.salary.has(Salary.salary_to >= filters.salary_from))
        if filters.salary_to is not None:
            conditions.append(Vacancy.salary.has(Salary.salary_from <= filters.salary_to))
        if filters.skill:
            conditions.append(Vacancy.skills.any(Skill.name.ilike(f"%{filters.skill}%")))
        return conditions

    def _all_salary_averages(self) -> list[float]:
        """Возвращает средние значения всех зарплатных вилок."""
        stmt = select(Salary.salary_from, Salary.salary_to)
        rows = self.session.execute(stmt).all()
        values: list[float] = []
        for salary_from, salary_to in rows:
            if salary_from is not None and salary_to is not None:
                values.append((salary_from + salary_to) / 2)
            elif salary_from is not None:
                values.append(float(salary_from))
            elif salary_to is not None:
                values.append(float(salary_to))
        return values


def vacancy_skills_table() -> Any:
    """Возвращает таблицу связи вакансий и навыков (ленивый импорт)."""
    from app.models.vacancy import vacancy_skills

    return vacancy_skills
