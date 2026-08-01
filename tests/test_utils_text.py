"""Тесты утилит обработки текста."""

from app.utils.text import find_technologies, normalize_skill_name, strip_html, truncate


class TestStripHtml:
    """Очистка HTML из описаний вакансий."""

    def test_removes_tags(self) -> None:
        assert strip_html("<p>Ищем <b>Python</b>-разработчика</p>") == "Ищем Python-разработчика"

    def test_unescapes_entities(self) -> None:
        assert strip_html("A &amp; B &lt; C") == "A & B < C"

    def test_normalizes_whitespace(self) -> None:
        assert strip_html("a  \n\n  b") == "a b"

    def test_empty_and_none(self) -> None:
        assert strip_html(None) == ""
        assert strip_html("") == ""


class TestTruncate:
    """Обрезка длинных текстов."""

    def test_short_text_unchanged(self) -> None:
        assert truncate("abc", 10) == "abc"

    def test_long_text_truncated(self) -> None:
        result = truncate("a" * 100, 10)
        assert len(result) == 10
        assert result.endswith("…")


class TestFindTechnologies:
    """Поиск упоминаний технологий в тексте."""

    def test_finds_known_technologies(self) -> None:
        text = "Требуется опыт работы с Python, Docker и PostgreSQL"
        assert find_technologies(text) == ["Docker", "PostgreSQL", "Python"]

    def test_aliases_resolved(self) -> None:
        assert find_technologies("k8s и postgres в проде") == ["Kubernetes", "PostgreSQL"]
        assert find_technologies("sklearn для моделей") == ["Scikit-learn"]

    def test_no_false_positives_inside_words(self) -> None:
        # "git" внутри "digital" не должно срабатывать
        assert find_technologies("digital marketing") == []

    def test_case_insensitive(self) -> None:
        assert find_technologies("FASTAPI и flask") == ["FastAPI", "Flask"]

    def test_deduplicates(self) -> None:
        assert find_technologies("Python python PYTHON") == ["Python"]

    def test_empty_text(self) -> None:
        assert find_technologies("") == []


class TestNormalizeSkillName:
    """Нормализация названий навыков."""

    def test_known_alias(self) -> None:
        assert normalize_skill_name("k8s") == "Kubernetes"
        assert normalize_skill_name("  docker-compose ") == "Docker Compose"

    def test_unknown_kept_as_is(self) -> None:
        assert normalize_skill_name("My Custom Tool") == "My Custom Tool"
