"""Тесты сервиса экспорта."""

import json

import pandas as pd
from sqlalchemy.orm import Session

from app.services.export import ExportService


class TestExportService:
    """Экспорт вакансий в файлы."""

    def test_to_dataframe(self, db_session: Session, make_vacancy) -> None:
        make_vacancy(name="Python Developer", skills=["Python", "Docker"])
        df = ExportService(db_session).to_dataframe()
        assert len(df) == 1
        row = df.iloc[0]
        assert row["name"] == "Python Developer"
        assert row["skills"] == "Python, Docker"
        assert row["salary_from"] == 101_000
        assert "–" in row["salary_text"]

    def test_to_dataframe_empty(self, db_session: Session) -> None:
        df = ExportService(db_session).to_dataframe()
        assert df.empty
        assert "hh_id" in df.columns

    def test_export_csv(self, db_session: Session, make_vacancy, tmp_path) -> None:
        make_vacancy()
        service = ExportService(db_session)
        service._settings.exports_dir = str(tmp_path)
        path = service.export_csv()
        assert path.exists()
        df = pd.read_csv(path)
        assert len(df) == 1

    def test_export_excel(self, db_session: Session, make_vacancy, tmp_path) -> None:
        make_vacancy()
        service = ExportService(db_session)
        service._settings.exports_dir = str(tmp_path)
        path = service.export_excel()
        assert path.exists()
        df = pd.read_excel(path)
        assert len(df) == 1

    def test_export_json(self, db_session: Session, make_vacancy, tmp_path) -> None:
        make_vacancy()
        service = ExportService(db_session)
        service._settings.exports_dir = str(tmp_path)
        path = service.export_json()
        assert path.exists()
        records = json.loads(path.read_text(encoding="utf-8"))
        assert len(records) == 1
        assert records[0]["hh_id"] == 30_001

    def test_export_without_salary(self, db_session: Session, make_vacancy, tmp_path) -> None:
        make_vacancy(with_salary=False)
        service = ExportService(db_session)
        service._settings.exports_dir = str(tmp_path)
        path = service.export_csv()
        df = pd.read_csv(path)
        assert df.iloc[0]["salary_text"] == "не указана"
