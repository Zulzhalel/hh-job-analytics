#!/usr/bin/env bash
# Прогон всех проверок качества кода: форматтеры, линтеры, типы, тесты.
set -euo pipefail

cd "$(dirname "$0")/.."

echo "==> black"
black --check app tests

echo "==> isort"
isort --check-only app tests

echo "==> flake8"
flake8 app tests

echo "==> mypy"
mypy app

echo "==> pytest с покрытием"
pytest --cov=app --cov-report=term-missing --cov-report=html

echo "==> Все проверки пройдены"
