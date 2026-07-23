"""Репозиторий работодателей."""

from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.employer import Employer
from app.models.salary import Salary
from app.models.vacancy import Vacancy
from app.repositories.base import BaseRepository
from app.schemas.analytics import TopItem


class EmployerRepository(BaseRepository[Employer]):
    """Операции над работодателями."""

    model = Employer

    def __init__(self, session: Session) -> None:
        """Инициализирует репозиторий сессией SQLAlchemy."""
        super().__init__(session)

    def get_by_hh_id(self, hh_id: int) -> Employer | None:
        """Возвращает работодателя по его ID в HH.ru."""
        stmt = select(Employer).where(Employer.hh_id == hh_id)
        return self.session.scalars(stmt).first()

    def upsert(self, data: dict[str, Any]) -> tuple[Employer, bool]:
        """Создаёт или обновляет работодателя по ``hh_id``.

        Args:
            data: поля работодателя из API (``hh_id`` обязателен).

        Returns:
            Кортеж (работодатель, был ли создан).
        """
        employer = self.get_by_hh_id(int(data["hh_id"]))
        if employer is None:
            employer = Employer(**data)
            self.add(employer)
            return employer, True
        for key, value in data.items():
            setattr(employer, key, value)
        self.session.flush()
        return employer, False

    def top_by_vacancies(self, limit: int = 15) -> list[TopItem]:
        """Топ работодателей по количеству вакансий со средней зарплатой."""
        salary_avg = (Salary.salary_from + Salary.salary_to) / 2
        stmt = (
            select(
                Employer.name,
                func.count(Vacancy.id).label("cnt"),
                func.avg(salary_avg).label("avg_salary"),
            )
            .join(Vacancy, Vacancy.employer_id == Employer.id)
            .outerjoin(Salary, Salary.vacancy_id == Vacancy.id)
            .group_by(Employer.id)
            .order_by(func.count(Vacancy.id).desc())
            .limit(limit)
        )
        rows = self.session.execute(stmt).all()
        return [
            TopItem(
                name=row.name,
                count=int(row.cnt),
                avg_salary=float(row.avg_salary) if row.avg_salary is not None else None,
            )
            for row in rows
        ]
