"""Тесты утилит форматирования."""

from app.utils.formatters import currency_symbol, format_number, format_salary


class TestCurrencySymbol:
    """Символы валют."""

    def test_known_currencies(self) -> None:
        assert currency_symbol("RUR") == "₽"
        assert currency_symbol("USD") == "$"
        assert currency_symbol("KZT") == "₸"

    def test_unknown_returns_code(self) -> None:
        assert currency_symbol("XXX") == "XXX"

    def test_none_returns_empty(self) -> None:
        assert currency_symbol(None) == ""


class TestFormatSalary:
    """Форматирование зарплатных вилок."""

    def test_range(self) -> None:
        assert format_salary(100_000, 150_000, "RUR") == "100 000 – 150 000 ₽"

    def test_only_from(self) -> None:
        assert format_salary(200_000, None, "USD") == "от 200 000 $"

    def test_only_to(self) -> None:
        assert format_salary(None, 300_000, None) == "до 300 000"

    def test_nothing(self) -> None:
        assert format_salary(None, None, None) == "не указана"


class TestFormatNumber:
    """Форматирование чисел с разделителями тысяч."""

    def test_thousands_separator(self) -> None:
        assert format_number(1_234_567) == "1 234 567"

    def test_none(self) -> None:
        assert format_number(None) == "—"

    def test_digits(self) -> None:
        assert format_number(1234.567, digits=2) == "1 234.57"
