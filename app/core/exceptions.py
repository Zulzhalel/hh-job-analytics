"""Прикладные исключения приложения.

Исключения образуют иерархию от :class:`AppError`, что позволяет
перехватывать их централизованно в обработчиках FastAPI и CLI.
"""


class AppError(Exception):
    """Базовое исключение приложения."""

    def __init__(self, message: str = "Application error") -> None:
        self.message = message
        super().__init__(message)


class HHApiError(AppError):
    """Ошибка при обращении к API HeadHunter."""

    def __init__(
        self, message: str = "HH API request failed", status_code: int | None = None
    ) -> None:
        self.status_code = status_code
        if status_code is not None:
            message = f"{message} (HTTP {status_code})"
        super().__init__(message)


class HHApiRateLimitError(HHApiError):
    """Превышен лимит запросов к API HeadHunter."""

    def __init__(self, message: str = "HH API rate limit exceeded") -> None:
        super().__init__(message, status_code=429)


class ParseError(AppError):
    """Ошибка разбора данных вакансии."""

    def __init__(self, message: str = "Failed to parse vacancy data") -> None:
        super().__init__(message)


class NotFoundError(AppError):
    """Запрашиваемая сущность не найдена в базе данных."""

    def __init__(self, entity: str = "Entity", entity_id: int | str | None = None) -> None:
        message = f"{entity} not found"
        if entity_id is not None:
            message = f"{entity} with id={entity_id} not found"
        super().__init__(message)
        self.entity = entity
        self.entity_id = entity_id


class ExportError(AppError):
    """Ошибка при экспорте данных."""

    def __init__(self, message: str = "Data export failed") -> None:
        super().__init__(message)
