"""Сервис работы с работодателями."""

from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.repositories.employer import EmployerRepository
from app.schemas.employer import EmployerRead, EmployerWithStats


class EmployerService:
    """Бизнес-логика выборок работодателей."""

    def __init__(self, session: Session) -> None:
        """Инициализирует сервис сессией SQLAlchemy."""
        self._repo = EmployerRepository(session)

    def list_employers(self, limit: int = 100) -> list[EmployerRead]:
        """Возвращает список работодателей."""
        return [EmployerRead.model_validate(e) for e in self._repo.get_all(limit=limit)]

    def get_employer(self, employer_id: int) -> EmployerRead:
        """Возвращает работодателя по ID.

        Raises:
            NotFoundError: работодатель не найден.
        """
        employer = self._repo.get(employer_id)
        if employer is None:
            raise NotFoundError("Employer", employer_id)
        return EmployerRead.model_validate(employer)

    def top_employers(self, limit: int = 15) -> list[EmployerWithStats]:
        """Топ работодателей с количеством вакансий и средней зарплатой."""
        result = []
        for item in self._repo.top_by_vacancies(limit):
            employer = next(
                (e for e in self._repo.get_all() if e.name == item.name),
                None,
            )
            result.append(
                EmployerWithStats(
                    id=employer.id if employer else 0,
                    hh_id=employer.hh_id if employer else 0,
                    name=item.name,
                    trusted=employer.trusted if employer else False,
                    vacancies_count=item.count,
                    avg_salary=item.avg_salary,
                )
            )
        return result
