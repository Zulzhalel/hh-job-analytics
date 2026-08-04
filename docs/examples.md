# Примеры использования

## CLI

```bash
# Полный сбор по запросам из настроек
python -m app.cli.main parse

# Сбор по конкретным запросам, регион Казахстан, глубже пагинация
python -m app.cli.main parse -q Python -q "Data Engineer" --area 40 --max-pages 10

# Только вакансии с зарплатой
python -m app.cli.main parse --only-with-salary

# Сводная аналитика в терминале
python -m app.cli.main analytics --top 10

# Краткая статистика
python -m app.cli.main stats

# Генерация графиков в reports/
python -m app.cli.main reports

# Экспорт
python -m app.cli.main export-csv
python -m app.cli.main export-excel --out market.xlsx
python -m app.cli.main export-json

# Очистка базы (с подтверждением)
python -m app.cli.main clear-db
python -m app.cli.main clear-db --yes
```

## REST API

```bash
# Запустить сбор по двум запросам
curl -X POST http://localhost:8000/api/v1/parse \
  -H "Content-Type: application/json" \
  -d '{"queries": ["Python", "Go"], "max_pages": 3}'

# Вакансии Python в Москве с зарплатой от 200k
curl "http://localhost:8000/api/v1/vacancies?query=python&city=москва&salary_from=200000"

# Общая аналитика
curl http://localhost:8000/api/v1/analytics | jq

# Зарплаты по опыту
curl http://localhost:8000/api/v1/analytics/salary | jq '.by_experience'
```

## Python API (как библиотека)

```python
from app.database.session import SessionLocal, init_db
from app.parser.service import ParserService
from app.schemas.parse import ParseRequest
from app.services.analytics import AnalyticsService

init_db()
with SessionLocal() as session:
    result = ParserService(session).run(ParseRequest(queries=["Python"]))
    print(f"Создано: {result.total_created}")

    stats = AnalyticsService(session).general_stats()
    print(f"Средняя зарплата: {stats.salary.average:,.0f}")
```

## Демо-данные без сети

```bash
python scripts/seed_demo.py   # 300 синтетических вакансий для проверки UI
```
