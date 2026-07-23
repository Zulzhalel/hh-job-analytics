"""Репозиторий навыков."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.skill import Skill
from app.models.vacancy import Vacancy, vacancy_skills
from app.repositories.base import BaseRepository
from app.schemas.analytics import TopItem


class SkillRepository(BaseRepository[Skill]):
    """Операции над навыками."""

    model = Skill

    def __init__(self, session: Session) -> None:
        """Инициализирует репозиторий сессией SQLAlchemy."""
        super().__init__(session)

    def get_by_name(self, name: str) -> Skill | None:
        """Возвращает навык по точному названию."""
        stmt = select(Skill).where(Skill.name == name)
        return self.session.scalars(stmt).first()

    def get_or_create(self, name: str) -> tuple[Skill, bool]:
        """Возвращает навык по имени, создавая при отсутствии.

        Returns:
            Кортеж (навык, был ли создан).
        """
        skill = self.get_by_name(name)
        if skill is not None:
            return skill, False
        skill = Skill(name=name)
        self.add(skill)
        return skill, True

    def top_by_vacancies(self, limit: int = 30) -> list[TopItem]:
        """Топ навыков по количеству вакансий, где они указаны."""
        rows = self.top_with_ids(limit)
        return [TopItem(name=name, count=count) for _, name, count in rows]

    def top_with_ids(self, limit: int = 30) -> list[tuple[int, str, int]]:
        """Топ навыков с их ID: список кортежей (id, название, количество)."""
        stmt = (
            select(Skill.id, Skill.name, func.count(vacancy_skills.c.vacancy_id).label("cnt"))
            .join(vacancy_skills, vacancy_skills.c.skill_id == Skill.id)
            .group_by(Skill.id)
            .order_by(func.count(vacancy_skills.c.vacancy_id).desc())
            .limit(limit)
        )
        rows = self.session.execute(stmt).all()
        return [(int(row.id), str(row.name), int(row.cnt)) for row in rows]

    def vacancies_with_skill_count(self) -> int:
        """Количество вакансий, у которых указан хотя бы один навык."""
        stmt = select(func.count(func.distinct(vacancy_skills.c.vacancy_id))).select_from(
            vacancy_skills.join(Vacancy, Vacancy.id == vacancy_skills.c.vacancy_id)
        )
        return int(self.session.scalar(stmt) or 0)
