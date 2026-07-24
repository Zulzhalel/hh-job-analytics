"""Форматирование значений для отображения в CLI и шаблонах."""

_CURRENCY_SYMBOLS: dict[str, str] = {
    "RUR": "₽",
    "RUB": "₽",
    "USD": "$",
    "EUR": "€",
    "KZT": "₸",
    "UAH": "₴",
    "BYN": "Br",
    "UZS": "so'm",
    "GEL": "₾",
    "KGS": "сом",
}


def currency_symbol(currency: str | None) -> str:
    """Возвращает символ валюты по её коду HH.ru."""
    if not currency:
        return ""
    return _CURRENCY_SYMBOLS.get(currency.upper(), currency.upper())


def format_salary(
    salary_from: int | None,
    salary_to: int | None,
    currency: str | None = None,
) -> str:
    """Форматирует зарплатную вилку в читаемую строку.

    Examples:
        >>> format_salary(100_000, 150_000, "RUR")
        '100 000 – 150 000 ₽'
        >>> format_salary(200_000, None, "USD")
        'от 200 000 $'
    """
    symbol = currency_symbol(currency)
    suffix = f" {symbol}" if symbol else ""

    def fmt(value: int) -> str:
        return f"{value:,}".replace(",", " ")

    if salary_from is not None and salary_to is not None:
        return f"{fmt(salary_from)} – {fmt(salary_to)}{suffix}"
    if salary_from is not None:
        return f"от {fmt(salary_from)}{suffix}"
    if salary_to is not None:
        return f"до {fmt(salary_to)}{suffix}"
    return "не указана"


def format_number(value: int | float | None, digits: int = 0) -> str:
    """Форматирует число с разделителями тысяч."""
    if value is None:
        return "—"
    if digits == 0:
        return f"{int(round(value)):,}".replace(",", " ")
    return f"{value:,.{digits}f}".replace(",", " ")
