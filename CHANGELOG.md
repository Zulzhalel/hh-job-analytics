# Changelog

Все заметные изменения проекта документируются здесь.
Формат основан на [Keep a Changelog](https://keepachangelog.com/ru/1.1.0/).

## [1.1.0] - 2026-08-10

### Добавлено

- Поддержка токена приложения HH.ru: HH закрыл анонимный доступ
  к `/vacancies` (403 без токена). Новая настройка `HH_ACCESS_TOKEN`,
  клиент автоматически добавляет заголовок `Authorization: Bearer`.
- Скрипт `scripts/get_hh_token.py` — получение токена приложения
  по `client_credentials` одной командой.

## [1.0.0] - 2026-08-04

### Добавлено

- Сбор вакансий через официальный API HH.ru: пагинация, ретраи с backoff,
  вежливая задержка между запросами, обработка rate-limit.
- Нормализация данных: очистка HTML-описаний, дедупликация навыков,
  устойчивость к неполным записям.
- Хранение в SQLite через SQLAlchemy 2.0: модели Vacancy, Employer, City,
  Skill, Salary со связями; upsert по `hh_id` — защита от дублей.
- Миграции Alembic (начальная схема).
- REST API `/api/v1`: вакансии (список с фильтрами и пагинацией, получение,
  удаление, очистка), аналитика, навыки, компании, города, зарплаты,
  запуск парсера.
- Веб-дашборд на Jinja2: Dashboard, Statistics, Charts, Vacancies,
  Companies, Skills, Salary Analytics.
- Аналитика: средняя/медианная/мин/макс зарплата, топы работодателей,
  городов и навыков, частота 21 технологии с учётом алиасов.
- Графики: bar, pie, histogram, heatmap, word cloud (matplotlib/seaborn),
  интерактивные line/bar (Plotly) — сохранение в `reports/`.
- CLI на Typer: `parse`, `analytics`, `stats`, `reports`, `export-csv`,
  `export-excel`, `export-json`, `clear-db`.
- Экспорт вакансий в CSV, Excel, JSON.
- Конфигурация через `.env` (pydantic-settings), цветное логирование.
- Dockerfile (multi-stage: production/development), docker-compose.yml,
  docker-compose.dev.yml.
- Тесты: unit + integration, покрытие ≥ 85%, мок HH API через `responses`.
- Качество кода: black, isort, flake8, mypy, pre-commit.
- CI: GitHub Actions (lint, тесты на 3.12/3.13, сборка Docker-образа),
  Dependabot.
- Документация: README, docs/{architecture,api,database,analytics,
  deployment,examples,sql}.md.
