"""Базовый репозиторий с типовыми CRUD-операциями."""

from typing import Generic, TypeVar

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.base import Base

ModelT = TypeVar("ModelT", bound=Base)


class BaseRepository(Generic[ModelT]):
    """Базовый репозиторий: типовые операции над одной ORM-моделью."""

    model: type[ModelT]

    def __init__(self, session: Session) -> None:
        """Инициализирует репозиторий сессией SQLAlchemy."""
        self.session = session

    def get(self, obj_id: int) -> ModelT | None:
        """Возвращает объект по первичному ключу или ``None``."""
        return self.session.get(self.model, obj_id)

    def get_all(self, limit: int | None = None) -> list[ModelT]:
        """Возвращает все объекты модели (опционально ограниченные)."""
        stmt = select(self.model)
        if limit is not None:
            stmt = stmt.limit(limit)
        return list(self.session.scalars(stmt).all())

    def count(self) -> int:
        """Возвращает общее количество записей."""
        from sqlalchemy import func

        return int(self.session.scalar(select(func.count()).select_from(self.model)) or 0)

    def add(self, obj: ModelT) -> ModelT:
        """Добавляет объект в сессию и сбрасывает изменения в БД."""
        self.session.add(obj)
        self.session.flush()
        return obj

    def delete(self, obj: ModelT) -> None:
        """Удаляет объект из базы данных."""
        self.session.delete(obj)
        self.session.flush()
