# Аналитика

Аналитический контур строится поверх собранной базы вакансий и не требует
обращений к API.

## Метрики

- **Зарплаты**: средняя, медиана, минимум, максимум по средним значениям вилок;
  разрезы по опыту, графику, городам и поисковым запросам.
- **Топы**: работодатели, города, навыки — по количеству вакансий.
- **Частота технологий**: 21 отслеживаемая технология (`app/utils/constants.py`).
  Поиск упоминаний идёт по названию вакансии, описанию и ключевым навыкам
  с учётом алиасов (`k8s` → Kubernetes, `sklearn` → Scikit-learn) и без
  ложных срабатываний внутри слов (`git` ≠ `digital`).

## Графики

Генерируются командой `python -m app.cli.main reports` в директорию `reports/`:

| Файл | Тип | Движок |
|---|---|---|
| `bar_top_cities.png` | Bar chart | matplotlib |
| `pie_experience.png` | Pie chart | matplotlib |
| `histogram_salaries.png` | Histogram | matplotlib |
| `heatmap_experience_city.png` | Heatmap | seaborn |
| `wordcloud_skills.png` | Word cloud | wordcloud |
| `line_vacancies_over_time.html` | Line chart | plotly (интерактивный) |
| `plotly_top_employers.html` | Bar chart | plotly (интерактивный) |
| `plotly_technologies.html` | Bar chart | plotly (интерактивный) |

Один сбойный график не роняет генерацию остальных — ошибка логируется,
цикл продолжается.

## Датасет

`AnalyticsDatasetBuilder` собирает вакансии в плоский `pandas.DataFrame`
с вычисляемыми колонками `salary_avg` и `skill_list`. Пустая база возвращает
пустой DataFrame с корректной схемой — графики при этом просто не строятся.

## Ограничения

- Зарплатная статистика считается в исходных валютах без конвертации —
  для смешанных валют фильтруйте выборку по региону.
- Медиана зарплат вычисляется в Python (SQLite не имеет агрегата MEDIAN);
  для текущих объёмов (десятки тысяч записей) это несущественно.
