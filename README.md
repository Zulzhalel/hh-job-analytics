<div align="center">

```
██╗  ██╗██╗  ██╗        ██╗ ██████╗ ██████╗      █████╗ ███╗   ██╗ █████╗ ██╗  ██╗   ██╗████████╗██╗ ██████╗███████╗
██║  ██║██║  ██║        ██║██╔═══██╗██╔══██╗    ██╔══██╗████╗  ██║██╔══██╗██║  ╚██╗ ██╔╝╚══██╔══╝██║██╔════╝██╔════╝
███████║███████║        ██║██║   ██║██████╔╝    ███████║██╔██╗ ██║███████║██║   ╚████╔╝    ██║   ██║██║     ███████╗
██╔══██║██╔══██║   ██   ██║██║   ██║██╔══██╗    ██╔══██║██║╚██╗██║██╔══██║██║    ╚██╔╝     ██║   ██║██║     ╚════██║
██║  ██║██║  ██║   ╚█████╔╝╚██████╔╝██████╔╝    ██║  ██║██║ ╚████║██║  ██║███████╗██║      ██║   ██║╚██████╗███████║
╚═╝  ╚═╝╚═╝  ╚═╝    ╚════╝  ╚═════╝ ╚═════╝     ╚═╝  ╚═╝╚═╝  ╚═══╝╚═╝  ╚═╝╚══════╝╚═╝      ╚═╝   ╚═╝ ╚═════╝╚══════╝
```

# HH.ru Job Parser & Analytics

**Парсер вакансий HH.ru через официальный API с аналитикой IT-рынка:
зарплаты, навыки, работодатели, города, графики и дашборд.**

[![CI](https://github.com/Zulzhalel/hh-job-analytics/actions/workflows/ci.yml/badge.svg)](https://github.com/Zulzhalel/hh-job-analytics/actions/workflows/ci.yml)
[![Coverage](https://img.shields.io/badge/coverage-85%25%2B-brightgreen)](https://github.com/Zulzhalel/hh-job-analytics)
[![Python](https://img.shields.io/badge/python-3.13-blue?logo=python&logoColor=white)](https://www.python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-red)](https://www.sqlalchemy.org)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Checked with mypy](https://img.shields.io/badge/mypy-checked-blue)](https://mypy-lang.org)
[![License: MIT](https://img.shields.io/badge/license-MIT-yellow.svg)](LICENSE)

</div>

---

## Описание

Приложение собирает вакансии с **HH.ru через [официальный API](https://github.com/hhru/api)**
(никакого HTML-парсинга), сохраняет их в базу с защитой от дублей и строит
аналитику рынка: зарплатные вилки, топ работодателей и городов, востребованные
навыки, частота технологий. Результаты доступны через **REST API** (Swagger),
**веб-дашборд**, **CLI** и **экспорт в CSV / Excel / JSON**.

Проект построен по **Clean Architecture**: HTTP-слой → сервисы → репозитории →
ORM-модели. Полная типизация (mypy strict-подобный конфиг), тесты с покрытием
85%+, CI на GitHub Actions, Docker.

## Features

**Парсер**

- Поиск вакансий по любым запросам (13 дефолтных: Python, Backend, FastAPI, Django, Go, Java, Frontend, React, DevOps, Data Engineer, QA, Data Analyst, ML Engineer)
- Фильтры: город (регион), зарплата, опыт, график, тип занятости
- Автоматическая пагинация с настраиваемым лимитом страниц
- Повторы запросов при ошибках и rate-limit (экспоненциальный backoff, `Retry-After`)
- Upsert по `hh_id` — повторный сбор обновляет записи, дублей нет
- Нормализация: очистка HTML-описаний, дедупликация навыков
- Настройки через `.env`, цветное логирование

**Аналитика**

- Средняя / медианная / минимальная / максимальная зарплата
- Топ работодателей, городов, навыков
- Частота 21 технологии (Python … PyTorch) с учётом алиасов (`k8s`, `sklearn`)
- Разрезы зарплат по опыту, графику, городам, поисковым запросам
- Графики: **bar, pie, line, histogram, heatmap, word cloud** → `reports/`
  (PNG на matplotlib/seaborn + интерактивные HTML на Plotly)

**Интерфейсы**

- REST API `/api/v1` со Swagger-документацией (`/docs`)
- Дашборд: Dashboard, Statistics, Charts, Vacancies, Companies, Skills, Salary Analytics
- CLI на Typer: `parse`, `analytics`, `stats`, `reports`, `export-csv`, `export-excel`, `export-json`, `clear-db`
- Экспорт: CSV, Excel, JSON

## Screenshots

| Dashboard | Statistics |
|---|---|
| ![Dashboard](docs/images/dashboard.png) | ![Statistics](docs/images/statistics.png) |

| Charts | Salary Analytics |
|---|---|
| ![Charts](docs/images/charts.png) | ![Salary](docs/images/salary.png) |

## Стек

Python 3.13 · FastAPI · Pydantic v2 · SQLAlchemy 2.0 · SQLite · Alembic ·
Requests · Pandas · Plotly · Matplotlib · Seaborn · WordCloud · Typer · Rich ·
Docker · Docker Compose · pytest (85%+) · GitHub Actions · Black · isort ·
flake8 · mypy · pre-commit

## Installation

### Docker (рекомендуется)

```bash
git clone https://github.com/Zulzhalel/hh-job-analytics.git
cd hh-job-analytics
cp .env.example .env
docker compose up --build
```

### Локально

```bash
git clone https://github.com/Zulzhalel/hh-job-analytics.git
cd hh-job-analytics
python3.13 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
uvicorn app.main:app --reload
```

Или одной командой: `bash scripts/run_dev.sh`.

## Quick Start

```bash
# 1. Собрать вакансии (13 дефолтных запросов)
python -m app.cli.main parse

# 2. Построить графики в reports/
python -m app.cli.main reports

# 3. Посмотреть аналитику в терминале
python -m app.cli.main analytics

# 4. Открыть дашборд и Swagger
#    http://localhost:8000  и  http://localhost:8000/docs
```

Быстрый сбор по своим запросам:

```bash
python -m app.cli.main parse -q Python -q "Data Engineer" --area 40 --max-pages 10
```

Демо-данные без сети (для проверки UI):

```bash
python scripts/seed_demo.py
```

## Docker

```bash
docker compose up --build                      # production
docker compose -f docker-compose.dev.yml up    # dev с hot-reload
docker compose --profile parser run --rm parser            # разовый сбор
docker compose -f docker-compose.dev.yml --profile tests run --rm tests  # тесты
```

`Dockerfile` — multi-stage: `production` (non-root user, healthcheck) и
`development` (dev-зависимости, `--reload`).

## Examples

```bash
# REST API
curl "http://localhost:8000/api/v1/vacancies?query=python&city=москва"
curl http://localhost:8000/api/v1/analytics | jq
curl -X POST http://localhost:8000/api/v1/parse -d '{"queries":["Python"]}' -H "Content-Type: application/json"

# Экспорт
python -m app.cli.main export-csv
python -m app.cli.main export-excel --out market.xlsx
```

Больше примеров — в [docs/examples.md](docs/examples.md).

## API

| Метод | Эндпоинт | Описание |
|---|---|---|
| GET | `/api/v1/vacancies` | Список вакансий (фильтры, пагинация) |
| GET | `/api/v1/vacancies/{id}` | Одна вакансия |
| DELETE | `/api/v1/vacancies/{id}` | Удалить вакансию |
| DELETE | `/api/v1/vacancies` | Очистить базу |
| GET | `/api/v1/analytics` | Общая аналитика |
| GET | `/api/v1/analytics/salary` | Зарплаты по категориям |
| GET | `/api/v1/skills` | Топ навыков |
| GET | `/api/v1/companies` | Топ работодателей |
| GET | `/api/v1/cities` | Топ городов |
| GET | `/api/v1/salary` | Сводная статистика зарплат |
| POST | `/api/v1/parse` | Запуск сбора |

Полная спецификация — [docs/api.md](docs/api.md) и `/docs` (Swagger UI).

## Architecture

Clean Architecture, зависимости направлены внутрь:

```
API (FastAPI/Jinja2) → Services → Repositories → Models (SQLAlchemy 2.0)
Parser → Client (ретраи) → Normalizer → Repositories (upsert)
Analytics → DatasetBuilder (pandas) → ChartGenerator (matplotlib/plotly)
```

SQL живёт только в репозиториях; сервисы не знают про FastAPI, роутеры — про SQLAlchemy.
Подробнее: [docs/architecture.md](docs/architecture.md).

## Project Tree

```
hh-job-analytics/
├── app/
│   ├── main.py                  # FastAPI factory, обработчики ошибок, lifespan
│   ├── api/
│   │   ├── deps.py              # DI: сессии БД
│   │   ├── web.py               # HTML-дашборд (7 страниц)
│   │   └── routes/              # vacancies, analytics, skills, companies,
│   │                            # cities, salary, parser
│   ├── core/
│   │   ├── exceptions.py        # иерархия AppError
│   │   └── logging.py           # цветные логи
│   ├── config/settings.py       # pydantic-settings + .env
│   ├── database/
│   │   ├── base.py              # Base, TimestampMixin
│   │   └── session.py           # engine, SessionLocal, init_db
│   ├── models/                  # Vacancy, Employer, City, Skill, Salary, vacancy_skills
│   ├── schemas/                 # Pydantic-схемы (common, vacancy, analytics, parse, …)
│   ├── repositories/            # base, vacancy, employer, skill, city
│   ├── services/                # vacancy, analytics, skill, employer, city, export, report
│   ├── analytics/
│   │   ├── builder.py           # pandas-датасеты
│   │   └── charts.py            # 8 графиков → reports/
│   ├── parser/
│   │   ├── client.py            # HHApiClient: пагинация, ретраи, backoff
│   │   ├── normalizer.py        # сырой JSON HH → DTO
│   │   └── service.py           # оркестрация сбора, защита от дублей
│   ├── utils/                   # constants (технологии, справочники), text, formatters
│   ├── cli/main.py              # Typer CLI
│   ├── templates/               # Jinja2: base + 7 страниц
│   └── static/css/style.css
├── alembic/                     # миграции (0001_initial)
├── tests/                       # unit + integration, моки API, ≥85% coverage
├── docs/                        # architecture, api, database, analytics, deployment, examples, sql
├── scripts/                     # run_dev.sh, check.sh, seed_demo.py
├── .github/                     # CI, Dependabot, issue/PR templates
├── Dockerfile                   # multi-stage
├── docker-compose.yml
├── docker-compose.dev.yml
├── requirements.txt / requirements-dev.txt
├── pyproject.toml               # black, isort, mypy, pytest, coverage
└── .env.example
```

## Analytics

| Метрика | Где |
|---|---|
| Средняя/медиана/min/max зарплата | `/salary-analytics`, `GET /api/v1/salary` |
| Топ работодателей | `/companies`, `GET /api/v1/companies` |
| Топ городов | `GET /api/v1/cities` |
| Топ навыков + доля спроса | `/skills`, `GET /api/v1/skills` |
| Частота технологий | `/skills`, `GET /api/v1/analytics` |
| Графики (8 штук) | `/charts`, `reports/` |

Подробнее: [docs/analytics.md](docs/analytics.md).

## Roadmap

- [x] Сбор через официальный API с ретраями и пагинацией
- [x] REST API + Swagger
- [x] Дашборд, графики, экспорт
- [x] Docker, CI, тесты 85%+
- [ ] PostgreSQL-конфигурация в compose
- [ ] История снимков зарплат во времени
- [ ] Уведомления о новых вакансиях (Telegram)
- [ ] Кэширование аналитики (Redis)

## Contributing

PR и issues приветствуются — см. [CONTRIBUTING.md](CONTRIBUTING.md).
Код проекта лицензирован под [MIT](LICENSE).

Перед PR: `bash scripts/check.sh` (black, isort, flake8, mypy, pytest + coverage).

## License

[MIT](LICENSE) © 2026 zool

## Author

**zool** — Python Backend Developer

- GitHub: [@zool](https://github.com/Zulzhalel)

## FAQ

**Почему официальный API, а не парсинг HTML?**
HTML-парсинг хрупок и нарушает условия использования. API HH.ru публичный,
стабильный, отдаёт структурированный JSON и не требует авторизации для поиска.

**Лимиты API HH.ru?**
Клиент делает вежливую задержку между запросами (`HH_REQUEST_DELAY`),
повторяет запросы при 429/5xx с экспоненциальным backoff и учитывает `Retry-After`.

**Почему SQLite?**
Zero-config для локальной аналитики. Переход на PostgreSQL — смена `DATABASE_URL`,
код не меняется (см. [docs/deployment.md](docs/deployment.md)).

**Как собрать вакансии по Казахстану?**
`--area 40` (Алматы) или полный список регионов: `curl https://api.hh.ru/areas`.

**База пустая, графики не строятся?**
Сначала `python -m app.cli.main parse`, затем `python -m app.cli.main reports`.

## Performance

- Сбор ~2000 вакансий (13 запросов × до 3 страниц по 100) — около 2–3 минут
  с учётом вежливых задержек между запросами.
- Постраничная выборка и `joinedload` связей — без N+1 на списках.
- Агрегаты аналитики считаются на стороне SQL (GROUP BY), pandas используется
  только для датасетов графиков и экспорта.
- Средняя медиана зарплат вычисляется в Python — O(n) по записям с зарплатой;
  при росте объёмов вынесется в SQL/PostgreSQL.
- Индексы: `hh_id` (уникальные), имена, `search_query` — фильтры и upsert быстрые.

