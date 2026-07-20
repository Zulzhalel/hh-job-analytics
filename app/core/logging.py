"""Настройка цветного логирования для всего приложения."""

import logging
import sys
from typing import Any

# ANSI-коды цветов для консольного вывода
_COLORS = {
    "DEBUG": "\033[36m",  # cyan
    "INFO": "\033[32m",  # green
    "WARNING": "\033[33m",  # yellow
    "ERROR": "\033[31m",  # red
    "CRITICAL": "\033[35m",  # magenta
}
_RESET = "\033[0m"


class ColoredFormatter(logging.Formatter):
    """Форматтер логов с цветной подсветкой уровня сообщения."""

    def format(self, record: logging.LogRecord) -> str:
        """Форматирует запись лога, добавляя цвет по уровню."""
        color = _COLORS.get(record.levelname, "")
        record.levelname = f"{color}{record.levelname}{_RESET}"
        record.name = f"\033[90m{record.name}{_RESET}"
        return super().format(record)


def setup_logging(level: str = "INFO") -> None:
    """Инициализирует корневой логгер приложения.

    Args:
        level: минимальный уровень логирования (DEBUG, INFO, WARNING, ...).
    """
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(
        ColoredFormatter(
            fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
    )

    root = logging.getLogger()
    root.setLevel(level.upper())
    root.handlers.clear()
    root.addHandler(handler)

    # Приглушаем чрезмерно болтливые сторонние логгеры
    for noisy in ("urllib3", "matplotlib", "asyncio"):
        logging.getLogger(noisy).setLevel(logging.WARNING)


def get_logger(name: str, **kwargs: Any) -> logging.Logger:
    """Возвращает именованный логгер модуля.

    Args:
        name: имя логгера, обычно ``__name__`` вызывающего модуля.

    Returns:
        Экземпляр :class:`logging.Logger`.
    """
    return logging.getLogger(name)
