"""Эндпоинт запуска парсера."""

from fastapi import APIRouter, status

from app.api.deps import DbSession
from app.parser.service import ParserService
from app.schemas.parse import ParseRequest, ParseResponse

router = APIRouter()


@router.post(
    "/parse",
    response_model=ParseResponse,
    status_code=status.HTTP_200_OK,
    summary="Запустить сбор вакансий из API HH.ru",
)
def run_parser(db: DbSession, request: ParseRequest | None = None) -> ParseResponse:
    """Запускает сбор вакансий по поисковым запросам.

    Повторный запуск обновляет существующие записи (upsert по ``hh_id``),
    дубли в базе не появляются.
    """
    return ParserService(db).run(request)
