"""Репозиторий городов."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.city import City
from app.models.salary import Salary
from app.models.vacancy import Vacancy
from app.repositories.base import BaseRepository
from app.schemas.analytics import TopItem


class CityRepository(BaseRepository[City]):
    """Операции над городами."""

    model = City

    def __init__(self, session: Session) -> None:
        """Инициализирует репозиторий сессией SQLAlchemy."""
        super().__init__(session)

    def get_by_hh_id(self, hh_id: int) -> City | None:
        """Возвращает город по ID региона HH.ru."""
        stmt = select(City).where(City.hh_id == hh_id)
        return self.session.scalars(stmt).first()

    def get_or_create(self, hh_id: int, name: str) -> tuple[City, bool]:
        """Возвращает город по ``hh_id``, создавая при отсутствии.

        Returns:
            Кортеж (город, был ли создан).
        """
        city = self.get_by_hh_id(hh_id)
        if city is not None:
            return city, False
        city = City(hh_id=hh_id, name=name)
        self.add(city)
        return city, True

    def top_by_vacancies(self, limit: int = 15) -> list[TopItem]:
        """Топ городов по количеству вакансий со средней зарплатой."""
        salary_avg = (Salary.salary_from + Salary.salary_to) / 2
        stmt = (
            select(
                City.name,
                func.count(Vacancy.id).label("cnt"),
                func.avg(salary_avg).label("avg_salary"),
            )
            .join(Vacancy, Vacancy.city_id == City.id)
            .outerjoin(Salary, Salary.vacancy_id == Vacancy.id)
            .group_by(City.id)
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
