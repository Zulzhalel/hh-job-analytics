"""CLI приложения: парсинг, аналитика, экспорт, статистика.

Запуск: ``python -m app.cli.main <команда>`` или ``hh-analytics <команда>``
после установки пакета.
"""

from typing import Annotated

import typer
from rich.console import Console
from rich.table import Table

from app.config.settings import get_settings
from app.core.logging import get_logger, setup_logging
from app.database.session import SessionLocal, init_db

logger = get_logger(__name__)
# highlight=False: Rich не раскрашивает числа bold'ом —
# вывод CLI остаётся чистым для grep/тестов.
console = Console(highlight=False)

app = typer.Typer(
    name="hh-analytics",
    help="Парсер вакансий HH.ru с аналитикой IT-рынка.",
    no_args_is_help=True,
    add_completion=False,
)


@app.command()
def parse(
    queries: Annotated[
        list[str] | None,
        typer.Option("--query", "-q", help="Поисковый запрос (можно несколько)"),
    ] = None,
    area_id: Annotated[
        int | None, typer.Option("--area", help="ID региона HH.ru (113 — Россия)")
    ] = None,
    max_pages: Annotated[
        int | None, typer.Option("--max-pages", help="Максимум страниц на запрос")
    ] = None,
    only_with_salary: Annotated[
        bool, typer.Option("--only-with-salary", help="Только вакансии с зарплатой")
    ] = False,
) -> None:
    """Собирает вакансии из API HH.ru и сохраняет их в базу."""
    from app.parser.service import ParserService
    from app.schemas.parse import ParseRequest

    setup_logging(get_settings().log_level)
    init_db()
    request = ParseRequest(
        queries=queries,
        area_id=area_id,
        max_pages=max_pages,
        only_with_salary=only_with_salary,
    )
    with console.status("[bold green]Собираю вакансии...[/bold green]"):
        with SessionLocal() as session:
            result = ParserService(session).run(request)

    table = Table(title="Результаты сбора", show_lines=False)
    for column in ("Запрос", "Найдено", "Забрано", "Создано", "Обновлено", "Ошибок"):
        table.add_column(column, justify="right" if column != "Запрос" else "left")
    for item in result.results:
        table.add_row(
            item.query,
            str(item.found),
            str(item.fetched),
            str(item.created),
            str(item.updated),
            str(item.errors),
        )
    console.print(table)
    console.print(
        f"[bold]Итого:[/bold] создано {result.total_created}, "
        f"обновлено {result.total_updated}, ошибок {result.total_errors}, "
        f"время {result.duration_seconds} c"
    )


@app.command()
def analytics(
    top_n: Annotated[int, typer.Option("--top", help="Размер топ-листов")] = 15,
) -> None:
    """Показывает сводную аналитику по собранной базе."""
    from app.services.analytics import AnalyticsService

    setup_logging(get_settings().log_level)
    init_db()
    with SessionLocal() as session:
        stats = AnalyticsService(session).general_stats(top_n=top_n)

    console.print(f"\n[bold cyan]Вакансий:[/bold cyan] {stats.total_vacancies}")
    console.print(f"[bold cyan]Работодателей:[/bold cyan] {stats.total_employers}")
    console.print(f"[bold cyan]Городов:[/bold cyan] {stats.total_cities}")
    console.print(f"[bold cyan]Навыков:[/bold cyan] {stats.total_skills}")

    salary = stats.salary
    if salary.vacancies_with_salary:
        console.print(
            f"\n[bold]Зарплаты[/bold] (по {salary.vacancies_with_salary} вакансиям): "
            f"средняя {salary.average:,.0f}, медиана {salary.median:,.0f}, "
            f"мин {salary.minimum:,.0f}, макс {salary.maximum:,.0f}".replace(",", " ")
        )

    for title, items in (
        ("Топ работодателей", stats.top_employers),
        ("Топ городов", stats.top_cities),
        ("Топ навыков", stats.top_skills),
    ):
        table = Table(title=title)
        table.add_column("Название")
        table.add_column("Вакансий", justify="right")
        for item in items[:top_n]:
            table.add_row(item.name, str(item.count))
        console.print(table)


@app.command(name="export-csv")
def export_csv(
    filename: Annotated[str, typer.Option("--out", help="Имя файла")] = "vacancies.csv",
) -> None:
    """Экспортирует вакансии в CSV."""
    from app.services.export import ExportService

    setup_logging(get_settings().log_level)
    init_db()
    with SessionLocal() as session:
        path = ExportService(session).export_csv(filename)
    console.print(f"[green]CSV сохранён:[/green] {path}")


@app.command(name="export-excel")
def export_excel(
    filename: Annotated[str, typer.Option("--out", help="Имя файла")] = "vacancies.xlsx",
) -> None:
    """Экспортирует вакансии в Excel."""
    from app.services.export import ExportService

    setup_logging(get_settings().log_level)
    init_db()
    with SessionLocal() as session:
        path = ExportService(session).export_excel(filename)
    console.print(f"[green]Excel сохранён:[/green] {path}")


@app.command(name="export-json")
def export_json(
    filename: Annotated[str, typer.Option("--out", help="Имя файла")] = "vacancies.json",
) -> None:
    """Экспортирует вакансии в JSON."""
    from app.services.export import ExportService

    setup_logging(get_settings().log_level)
    init_db()
    with SessionLocal() as session:
        path = ExportService(session).export_json(filename)
    console.print(f"[green]JSON сохранён:[/green] {path}")


@app.command(name="clear-db")
def clear_db(
    yes: Annotated[bool, typer.Option("--yes", "-y", help="Подтвердить без вопроса")] = False,
) -> None:
    """Удаляет все вакансии из базы данных."""
    from app.services.vacancy import VacancyService

    setup_logging(get_settings().log_level)
    init_db()
    if not yes:
        confirmed = typer.confirm("Удалить ВСЕ вакансии из базы?")
        if not confirmed:
            console.print("[yellow]Отменено[/yellow]")
            raise typer.Abort()
    with SessionLocal() as session:
        deleted = VacancyService(session).clear_all()
    console.print(f"[green]Удалено вакансий:[/green] {deleted}")


@app.command()
def stats() -> None:
    """Краткая статистика базы одной строкой."""
    from app.services.analytics import AnalyticsService

    setup_logging(get_settings().log_level)
    init_db()
    with SessionLocal() as session:
        summary = AnalyticsService(session).general_stats(top_n=0)
    salary = summary.salary
    console.print(
        f"Вакансий: {summary.total_vacancies} | "
        f"Работодателей: {summary.total_employers} | "
        f"Городов: {summary.total_cities} | "
        f"Навыков: {summary.total_skills} | "
        f"С зарплатой: {salary.vacancies_with_salary}"
    )


@app.command()
def reports() -> None:
    """Перестраивает все графики аналитики в reports/."""
    from app.services.report import ReportService

    setup_logging(get_settings().log_level)
    init_db()
    with console.status("[bold green]Строю графики...[/bold green]"):
        with SessionLocal() as session:
            paths = ReportService(session).build_reports()
    if not paths:
        console.print("[yellow]База пуста — сначала запустите parse[/yellow]")
        return
    for path in paths:
        console.print(f"[green]✓[/green] {path}")


if __name__ == "__main__":
    app()
