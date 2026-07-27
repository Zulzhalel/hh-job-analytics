"""Сервис работы с навыками."""

from sqlalchemy.orm import Session

from app.repositories.skill import SkillRepository
from app.schemas.skill import SkillRead, SkillWithStats


class SkillService:
    """Бизнес-логика выборок навыков."""

    def __init__(self, session: Session) -> None:
        """Инициализирует сервис сессией SQLAlchemy."""
        self._repo = SkillRepository(session)

    def list_skills(self, limit: int = 100) -> list[SkillRead]:
        """Возвращает список навыков."""
        return [SkillRead.model_validate(s) for s in self._repo.get_all(limit=limit)]

    def top_skills(self, limit: int = 30) -> list[SkillWithStats]:
        """Топ навыков с долей вакансий, где навык указан."""
        total_with_skills = max(self._repo.vacancies_with_skill_count(), 1)
        return [
            SkillWithStats(
                id=skill_id,
                name=name,
                vacancies_count=count,
                demand_share=round(count / total_with_skills, 4),
            )
            for skill_id, name, count in self._repo.top_with_ids(limit)
        ]
