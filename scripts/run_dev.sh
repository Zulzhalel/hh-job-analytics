#!/usr/bin/env bash
# Быстрый старт проекта: venv, зависимости, миграции, запуск сервера.
set -euo pipefail

cd "$(dirname "$0")/.."

echo "==> Создаю виртуальное окружение (.venv)"
python3.13 -m venv .venv
source .venv/bin/activate

echo "==> Устанавливаю зависимости"
pip install --upgrade pip
pip install -r requirements.txt
pip install -r requirements-dev.txt

if [ ! -f .env ]; then
    echo "==> Копирую .env.example в .env"
    cp .env.example .env
fi

echo "==> Применяю миграции Alembic"
alembic upgrade head

echo "==> Готово. Запускаю сервер на http://localhost:8000"
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
