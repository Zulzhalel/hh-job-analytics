"""Генерация графиков аналитики: matplotlib (PNG) и Plotly (HTML)."""

from collections import Counter
from pathlib import Path

# fmt: off — импорты после matplotlib.use() намеренны: backend задаётся до pyplot
import matplotlib

matplotlib.use("Agg")  # рендеринг без GUI — для серверов и Docker

import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402
import plotly.express as px  # noqa: E402
import plotly.graph_objects as go  # noqa: E402
import seaborn as sns  # noqa: E402
from wordcloud import WordCloud  # noqa: E402

from app.analytics.builder import AnalyticsDatasetBuilder  # noqa: E402
from app.config.settings import Settings, get_settings  # noqa: E402
from app.core.logging import get_logger  # noqa: E402
from app.utils.constants import TRACKED_TECHNOLOGIES  # noqa: E402
from app.utils.text import find_technologies  # noqa: E402

# fmt: on

logger = get_logger(__name__)

# Единая палитра графиков
_PRIMARY_COLOR = "#4C78A8"
_SECONDARY_COLOR = "#F58518"
_PALETTE = "viridis"


class ChartGenerator:
    """Строит и сохраняет все графики аналитики в ``reports/``.

    Матрица артефактов:
        - PNG (matplotlib): bar, pie, histogram, heatmap, word cloud;
        - HTML (plotly): интерактивные версии bar, pie, line.
    """

    def __init__(
        self,
        builder: AnalyticsDatasetBuilder,
        settings: Settings | None = None,
    ) -> None:
        """Инициализирует генератор билдером датасета и настройками."""
        self._builder = builder
        self._settings = settings or get_settings()
        sns.set_theme(style="whitegrid")

    @property
    def reports_dir(self) -> Path:
        """Директория сохранения отчётов."""
        return self._settings.reports_path

    # ------------------------------------------------------------------
    # Оркестрация
    # ------------------------------------------------------------------

    def generate_all(self) -> list[Path]:
        """Генерирует полный набор графиков; возвращает пути к файлам."""
        df = self._builder.build()
        if df.empty:
            logger.warning("База вакансий пуста — графики не построены")
            return []

        generators = [
            self.bar_top_cities,
            self.pie_experience,
            self.histogram_salaries,
            self.heatmap_experience_city,
            self.word_cloud_skills,
            self.line_vacancies_over_time,
            self.plotly_top_employers,
            self.plotly_technologies,
        ]
        generated: list[Path] = []
        for generator in generators:
            try:
                path = generator(df)
            except Exception as exc:  # noqa: BLE001 — один сбой не должен ронять отчёт
                logger.error("Ошибка генерации %s: %s", generator.__name__, exc)
                continue
            if path is not None:
                generated.append(path)
        logger.info("Сгенерировано %d графиков в %s", len(generated), self.reports_dir)
        return generated

    # ------------------------------------------------------------------
    # Matplotlib (PNG)
    # ------------------------------------------------------------------

    def bar_top_cities(self, df: pd.DataFrame) -> Path | None:
        """Bar chart: топ городов по количеству вакансий."""
        top = df["city"].dropna().value_counts().head(self._settings.top_n)
        if top.empty:
            return None
        fig, ax = plt.subplots(figsize=(12, 6))
        top.sort_values().plot.barh(ax=ax, color=_PRIMARY_COLOR)
        ax.set_title("Топ городов по количеству вакансий", fontsize=14)
        ax.set_xlabel("Количество вакансий")
        ax.set_ylabel("")
        for index, value in enumerate(top.sort_values()):
            ax.text(value, index, f" {value}", va="center", fontsize=9)
        fig.tight_layout()
        return self._save_fig(fig, "bar_top_cities.png")

    def pie_experience(self, df: pd.DataFrame) -> Path | None:
        """Pie chart: распределение вакансий по требуемому опыту."""
        counts = df["experience"].value_counts()
        if counts.empty:
            return None
        fig, ax = plt.subplots(figsize=(8, 8))
        ax.pie(
            counts,
            labels=counts.index,
            autopct="%1.1f%%",
            startangle=90,
            colors=sns.color_palette(_PALETTE, len(counts)),
        )
        ax.set_title("Распределение вакансий по опыту работы", fontsize=14)
        fig.tight_layout()
        return self._save_fig(fig, "pie_experience.png")

    def histogram_salaries(self, df: pd.DataFrame) -> Path | None:
        """Histogram: распределение средних значений зарплатных вилок."""
        salaries = df["salary_avg"].dropna()
        if salaries.empty:
            return None
        fig, ax = plt.subplots(figsize=(12, 6))
        ax.hist(salaries, bins=40, color=_PRIMARY_COLOR, edgecolor="white")
        ax.axvline(
            salaries.median(),
            color=_SECONDARY_COLOR,
            linestyle="--",
            linewidth=2,
            label=f"Медиана: {salaries.median():,.0f}".replace(",", " "),
        )
        ax.set_title("Распределение зарплат", fontsize=14)
        ax.set_xlabel("Среднее значение вилки")
        ax.set_ylabel("Количество вакансий")
        ax.legend()
        fig.tight_layout()
        return self._save_fig(fig, "histogram_salaries.png")

    def heatmap_experience_city(self, df: pd.DataFrame) -> Path | None:
        """Heatmap: медианная зарплата по городам и опыту работы."""
        data = df.dropna(subset=["salary_avg", "city"])
        if data.empty:
            return None
        top_cities = data["city"].value_counts().head(8).index
        pivot = (
            data[data["city"].isin(top_cities)]
            .pivot_table(
                values="salary_avg",
                index="city",
                columns="experience",
                aggfunc="median",
            )
            .fillna(0)
        )
        if pivot.empty:
            return None
        fig, ax = plt.subplots(figsize=(12, 7))
        sns.heatmap(
            pivot,
            annot=True,
            fmt=".0f",
            cmap=_PALETTE,
            linewidths=0.5,
            ax=ax,
            cbar_kws={"label": "Медианная зарплата"},
        )
        ax.set_title("Медианная зарплата: город × опыт", fontsize=14)
        ax.set_xlabel("Опыт работы")
        ax.set_ylabel("")
        fig.tight_layout()
        return self._save_fig(fig, "heatmap_experience_city.png")

    def word_cloud_skills(self, df: pd.DataFrame) -> Path | None:
        """Word cloud: облако ключевых навыков."""
        counter: Counter[str] = Counter()
        for skills in df["skill_list"]:
            counter.update(skills)
        if not counter:
            return None
        cloud = WordCloud(
            width=1400,
            height=700,
            background_color="white",
            colormap=_PALETTE,
            max_words=150,
            prefer_horizontal=0.9,
        ).generate_from_frequencies(counter)
        fig, ax = plt.subplots(figsize=(14, 7))
        ax.imshow(cloud, interpolation="bilinear")
        ax.axis("off")
        ax.set_title("Облако ключевых навыков", fontsize=14)
        fig.tight_layout()
        return self._save_fig(fig, "wordcloud_skills.png")

    def line_vacancies_over_time(self, df: pd.DataFrame) -> Path | None:
        """Line chart (Plotly): динамика публикаций вакансий по неделям."""
        dated = df.dropna(subset=["published_at"])
        if dated.empty:
            return None
        weekly = (
            dated.set_index("published_at").resample("W")["name"].count().reset_index(name="count")
        )
        if weekly.empty:
            return None
        fig = px.line(
            weekly,
            x="published_at",
            y="count",
            title="Динамика публикаций вакансий (по неделям)",
            labels={"published_at": "Неделя", "count": "Количество вакансий"},
            markers=True,
        )
        fig.update_traces(line_color=_PRIMARY_COLOR)
        return self._save_plotly(fig, "line_vacancies_over_time.html")

    # ------------------------------------------------------------------
    # Plotly (HTML)
    # ------------------------------------------------------------------

    def plotly_top_employers(self, df: pd.DataFrame) -> Path | None:
        """Интерактивный bar chart: топ работодателей."""
        top = df["employer"].dropna().value_counts().head(self._settings.top_n)
        if top.empty:
            return None
        fig = px.bar(
            x=top.values,
            y=top.index,
            orientation="h",
            title="Топ работодателей по количеству вакансий",
            labels={"x": "Количество вакансий", "y": ""},
            color=top.values,
            color_continuous_scale=_PALETTE,
        )
        fig.update_layout(showlegend=False, yaxis={"categoryorder": "total ascending"})
        return self._save_plotly(fig, "plotly_top_employers.html")

    def plotly_technologies(self, df: pd.DataFrame) -> Path | None:
        """Интерактивный bar chart: частота отслеживаемых технологий."""
        counters: dict[str, int] = {tech: 0 for tech in TRACKED_TECHNOLOGIES}
        for _, row in df.iterrows():
            haystack = " ".join([str(row["name"]), " ".join(row["skill_list"])])
            for tech in find_technologies(haystack):
                if tech in counters:
                    counters[tech] += 1
        series = pd.Series(counters).sort_values(ascending=False)
        series = series[series > 0]
        if series.empty:
            return None
        fig = px.bar(
            x=series.index,
            y=series.values,
            title="Частота технологий в вакансиях",
            labels={"x": "", "y": "Количество вакансий"},
            color=series.values,
            color_continuous_scale=_PALETTE,
        )
        fig.update_layout(showlegend=False)
        return self._save_plotly(fig, "plotly_technologies.html")

    # ------------------------------------------------------------------
    # Сохранение
    # ------------------------------------------------------------------

    def _save_fig(self, fig: plt.Figure, filename: str) -> Path:
        """Сохраняет matplotlib-фигуру в PNG и закрывает её."""
        path = self.reports_dir / filename
        fig.savefig(path, dpi=150, bbox_inches="tight")
        plt.close(fig)
        logger.info("График сохранён: %s", path)
        return path

    def _save_plotly(self, fig: go.Figure, filename: str) -> Path:
        """Сохраняет plotly-фигуру в автономный HTML-файл."""
        path = self.reports_dir / filename
        fig.write_html(path, include_plotlyjs="cdn", full_html=True)
        logger.info("График сохранён: %s", path)
        return path
