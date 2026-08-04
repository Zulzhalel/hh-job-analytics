# Деплой

## Docker (рекомендуется)

```bash
cp .env.example .env   # при необходимости поправьте настройки
docker compose up --build
```

Приложение: http://localhost:8000, документация: http://localhost:8000/docs.

Одноразовый сбор вакансий внутри Compose:

```bash
docker compose --profile parser run --rm parser
```

## Dev-режим с hot-reload

```bash
docker compose -f docker-compose.dev.yml up --build
```

Код монтируется с хоста, uvicorn перезапускается при изменениях.
Тесты в контейнере:

```bash
docker compose -f docker-compose.dev.yml --profile tests run --rm tests
```

## Без Docker

```bash
python3.13 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
alembic upgrade head
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Или одной командой: `bash scripts/run_dev.sh`.

## Переменные окружения

Все настройки описаны в `.env.example`. Ключевые:

| Переменная | Назначение | По умолчанию |
|---|---|---|
| `DATABASE_URL` | Строка подключения SQLAlchemy | `sqlite:///./data/hh_analytics.db` |
| `HH_AREA_ID` | Регион сбора (113 — Россия, 40 — Казахстан) | `113` |
| `HH_MAX_PAGES` | Максимум страниц на запрос | `20` |
| `HH_USER_AGENT` | User-Agent для API HH (укажите свой контакт) | шаблонный |
| `DEBUG` | Dev-режим (auto-create таблиц, подробные логи) | `false` |

## PostgreSQL вместо SQLite

```bash
DATABASE_URL=postgresql+psycopg://user:pass@host:5432/hh alembic upgrade head
```

## Production-замечания

- За реверс-прокси (nginx) добавьте `--proxy-headers` к uvicorn.
- Для регулярного сбора используйте cron/systemd-timer с `python -m app.cli.main parse`.
- Директории `data/`, `reports/`, `exports/` — stateful, вынесены в volumes.
