"""Сервис работы с городами."""

from sqlalchemy.orm import Session

from app.repositories.city import CityRepository
from app.schemas.analytics import TopItem
from app.schemas.city import CityRead


class CityService:
    """Бизнес-логика выборок городов."""

    def __init__(self, session: Session) -> None:
        """Инициализирует сервис сессией SQLAlchemy."""
        self._repo = CityRepository(session)

    def list_cities(self, limit: int = 100) -> list[CityRead]:
        """Возвращает список городов."""
        return [CityRead.model_validate(c) for c in self._repo.get_all(limit=limit)]

    def top_cities(self, limit: int = 15) -> list[TopItem]:
        """Топ городов по количеству вакансий."""
        return self._repo.top_by_vacancies(limit)
