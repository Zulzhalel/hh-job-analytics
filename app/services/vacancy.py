"""Сервис работы с вакансиями."""

from sqlalchemy.orm import Session

from app.core.exceptions import NotFoundError
from app.repositories.vacancy import VacancyRepository
from app.schemas.common import PaginatedResponse
from app.schemas.vacancy import VacancyFilter, VacancyRead


class VacancyService:
    """Бизнес-логика выборок и удаления вакансий."""

    def __init__(self, session: Session) -> None:
        """Инициализирует сервис сессией SQLAlchemy."""
        self._repo = VacancyRepository(session)

    def list_vacancies(
        self,
        filters: VacancyFilter | None = None,
        page: int = 1,
        per_page: int = 20,
    ) -> PaginatedResponse[VacancyRead]:
        """Возвращает постраничный список вакансий по фильтрам."""
        items, total = self._repo.get_filtered(
            filters=filters,
            offset=(page - 1) * per_page,
            limit=per_page,
        )
        pages = max(1, -(-total // per_page))  # округление вверх
        return PaginatedResponse[VacancyRead](
            items=[VacancyRead.model_validate(item) for item in items],
            total=total,
            page=page,
            per_page=per_page,
            pages=pages,
        )

    def get_vacancy(self, vacancy_id: int) -> VacancyRead:
        """Возвращает одну вакансию со всеми связями.

        Raises:
            NotFoundError: вакансия не найдена.
        """
        vacancy = self._repo.get_detailed(vacancy_id)
        if vacancy is None:
            raise NotFoundError("Vacancy", vacancy_id)
        return VacancyRead.model_validate(vacancy)

    def delete_vacancy(self, vacancy_id: int) -> None:
        """Удаляет вакансию.

        Raises:
            NotFoundError: вакансия не найдена.
        """
        if not self._repo.delete_by_id(vacancy_id):
            raise NotFoundError("Vacancy", vacancy_id)
        self._repo.session.commit()

    def clear_all(self) -> int:
        """Удаляет все вакансии; возвращает число удалённых."""
        deleted = self._repo.clear_all()
        self._repo.session.commit()
        return deleted
