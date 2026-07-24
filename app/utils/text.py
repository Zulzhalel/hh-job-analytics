"""Обработка текста вакансий: очистка HTML, нормализация, поиск технологий."""

import re
from html import unescape

from app.utils.constants import TECHNOLOGY_ALIASES

_TAG_RE = re.compile(r"<[^>]+>")
_BLOCK_TAG_RE = re.compile(
    r"</?(?:p|div|br|li|ul|ol|tr|td|table|h[1-6]|blockquote|section|article)[^>]*>",
    re.IGNORECASE,
)
_WHITESPACE_RE = re.compile(r"\s+")


def strip_html(text: str | None) -> str:
    """Удаляет HTML-теги и сущности, нормализует пробельные символы.

    Блочные теги (``<p>``, ``<br>``, ``<li>``…) заменяются пробелом,
    инлайновые (``<b>``, ``<i>``, ``<span>``…) — пустой строкой,
    чтобы не разрывать слова вроде «<b>Python</b>-разработчик».

    API HH.ru возвращает описания вакансий в HTML — для хранения
    и анализа удобнее чистый текст.
    """
    if not text:
        return ""
    with_blocks = _BLOCK_TAG_RE.sub(" ", text)
    without_tags = _TAG_RE.sub("", with_blocks)
    return _WHITESPACE_RE.sub(" ", unescape(without_tags)).strip()


def truncate(text: str, max_length: int = 500) -> str:
    """Обрезает текст до заданной длины с многоточием."""
    if len(text) <= max_length:
        return text
    return text[: max_length - 1].rstrip() + "…"


def find_technologies(text: str) -> list[str]:
    """Находит упоминания отслеживаемых технологий в произвольном тексте.

    Поиск идёт по алиасам (:data:`TECHNOLOGY_ALIASES`) без учёта регистра,
    результат дедуплицирован до канонических названий.

    Args:
        text: название, описание вакансии или список навыков одной строкой.

    Returns:
        Отсортированный список канонических названий технологий.
    """
    lowered = f" {text.lower()} "
    found: set[str] = set()
    for alias, canonical in TECHNOLOGY_ALIASES.items():
        # Токенизированный поиск: алиас должен быть отдельным словосочетанием,
        # чтобы "git" не срабатывал внутри "digital".
        pattern = re.escape(alias)
        if re.search(rf"(?<![a-z0-9+#.]){pattern}(?![a-z0-9+#.])", lowered):
            found.add(canonical)
    return sorted(found)


def normalize_skill_name(name: str) -> str:
    """Приводит название навыка к каноническому виду, если оно известно."""
    return TECHNOLOGY_ALIASES.get(name.strip().lower(), name.strip())
