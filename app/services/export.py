"""Сервис экспорта вакансий в CSV, Excel и JSON."""

import csv
import json
from pathlib import Path

import pandas as pd
from sqlalchemy.orm import Session

from app.config.settings import Settings, get_settings
from app.core.exceptions import ExportError
from app.core.logging import get_logger
from app.repositories.vacancy import VacancyRepository
from app.utils.formatters import format_salary

logger = get_logger(__name__)

# Колонки экспортируемого набора данных
_EXPORT_COLUMNS = [
    "hh_id",
    "name",
    "employer",
    "city",
    "salary_from",
    "salary_to",
    "currency",
    "salary_text",
    "experience",
    "employment",
    "schedule",
    "professional_role",
    "search_query",
    "skills",
    "published_at",
    "alternate_url",
]


class ExportService:
    """Формирует датасет из базы и сохраняет его в файлы."""

    def __init__(self, session: Session, settings: Settings | None = None) -> None:
        """Инициализирует сервис сессией БД и настройками."""
        self._repo = VacancyRepository(session)
        self._settings = settings or get_settings()

    def to_dataframe(self) -> pd.DataFrame:
        """Собирает все вакансии в плоский ``pandas.DataFrame``."""
        vacancies = self._repo.get_all_for_analytics()
        rows = []
        for vacancy in vacancies:
            salary = vacancy.salary
            rows.append(
                {
                    "hh_id": vacancy.hh_id,
                    "name": vacancy.name,
                    "employer": vacancy.employer.name if vacancy.employer else None,
                    "city": vacancy.city.name if vacancy.city else None,
                    "salary_from": salary.salary_from if salary else None,
                    "salary_to": salary.salary_to if salary else None,
                    "currency": salary.currency if salary else None,
                    "salary_text": format_salary(
                        salary.salary_from if salary else None,
                        salary.salary_to if salary else None,
                        salary.currency if salary else None,
                    ),
                    "experience": vacancy.experience,
                    "employment": vacancy.employment,
                    "schedule": vacancy.schedule,
                    "professional_role": vacancy.professional_role,
                    "search_query": vacancy.search_query,
                    "skills": ", ".join(skill.name for skill in vacancy.skills),
                    "published_at": (
                        vacancy.published_at.isoformat() if vacancy.published_at else None
                    ),
                    "alternate_url": vacancy.alternate_url,
                }
            )
        return pd.DataFrame(rows, columns=_EXPORT_COLUMNS)

    def export_csv(self, filename: str = "vacancies.csv") -> Path:
        """Экспортирует вакансии в CSV-файл; возвращает путь к файлу."""
        path = self._settings.exports_path / filename
        df = self.to_dataframe()
        try:
            df.to_csv(
                path,
                index=False,
                quoting=csv.QUOTE_MINIMAL,
                encoding="utf-8-sig",
            )
        except OSError as exc:
            raise ExportError(f"Не удалось записать CSV: {exc}") from exc
        logger.info("Экспортировано %d вакансий в %s", len(df), path)
        return path

    def export_excel(self, filename: str = "vacancies.xlsx") -> Path:
        """Экспортирует вакансии в Excel-файл; возвращает путь к файлу."""
        path = self._settings.exports_path / filename
        df = self.to_dataframe()
        try:
            df.to_excel(path, index=False, sheet_name="Vacancies")
        except (OSError, ValueError) as exc:
            raise ExportError(f"Не удалось записать Excel: {exc}") from exc
        logger.info("Экспортировано %d вакансий в %s", len(df), path)
        return path

    def export_json(self, filename: str = "vacancies.json") -> Path:
        """Экспортирует вакансии в JSON-файл; возвращает путь к файлу."""
        path = self._settings.exports_path / filename
        df = self.to_dataframe()
        try:
            records = df.where(pd.notna(df), None).to_dict(orient="records")
            path.write_text(
                json.dumps(records, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
        except (OSError, TypeError) as exc:
            raise ExportError(f"Не удалось записать JSON: {exc}") from exc
        logger.info("Экспортировано %d вакансий в %s", len(df), path)
        return path
