# Contributing

Спасибо за интерес к проекту! Вклад приветствуется: баг-репорты, идеи, PR.

## Настройка окружения

```bash
git clone https://github.com/<your-username>/hh-job-analytics.git
cd hh-job-analytics
python3.13 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env
alembic upgrade head
pre-commit install
```

## Процесс

1. Создайте issue или обсудите идею в существующем.
2. Форкните репозиторий, создайте ветку от `main`:
   `git checkout -b feature/my-change`.
3. Пишите код, следуя стилю проекта (см. ниже).
4. Убедитесь, что `bash scripts/check.sh` проходит целиком.
5. Откройте PR с описанием изменений.

## Стиль кода

- Python 3.13, типизация везде (`mypy --disallow-untyped-defs`).
- Форматирование: `black` + `isort` (line-length 100).
- Docstrings на русском для всех публичных функций и классов.
- Комментарии — только там, где неочевидно «почему», а не «что».
- Слои: HTTP → сервисы → репозитории → модели. SQL только в репозиториях.

## Тесты

- Каждая новая функция — с тестами (unit + integration там, где уместно).
- Покрытие не ниже 85%: `pytest --cov=app --cov-report=term-missing`.
- HTTP к HH API в тестах мокается через `responses` / фейковый клиент.

## Коммиты

Осмысленные сообщения в повелительном наклонении:
`add skill demand share to analytics`, `fix pagination off-by-one`.
