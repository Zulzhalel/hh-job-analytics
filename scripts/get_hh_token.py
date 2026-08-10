"""Получение токена приложения HH.ru по client credentials.

HH закрыл анонимный доступ к ``/vacancies``: без токена API отвечает
``403 Forbidden``. Токен приложения создаётся один раз и действует
бессрочно, пока его не перевыпустить.

Использование::

    PYTHONPATH=. python scripts/get_hh_token.py CLIENT_ID CLIENT_SECRET

``CLIENT_ID`` и ``CLIENT_SECRET`` выдаются при регистрации приложения
на https://dev.hh.ru/admin. Полученный токен положите в ``.env``::

    HH_ACCESS_TOKEN=...
"""

import sys

import requests

TOKEN_URL = "https://api.hh.ru/oauth/token"


def get_app_token(client_id: str, client_secret: str) -> str:
    """Запрашивает токен приложения по grant_type=client_credentials.

    Args:
        client_id: Client ID зарегистрированного приложения.
        client_secret: Client Secret приложения.

    Returns:
        Строка access-токена.

    Raises:
        SystemExit: если API вернул ошибку (неверные креды и т.п.).
    """
    response = requests.post(
        TOKEN_URL,
        data={
            "grant_type": "client_credentials",
            "client_id": client_id,
            "client_secret": client_secret,
        },
        timeout=30,
    )
    if response.status_code != 200:
        print(f"Ошибка {response.status_code}: {response.text}", file=sys.stderr)
        sys.exit(1)
    return str(response.json()["access_token"])


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Использование: get_hh_token.py CLIENT_ID CLIENT_SECRET", file=sys.stderr)
        sys.exit(2)
    token = get_app_token(sys.argv[1], sys.argv[2])
    print("Токен приложения (добавьте в .env):")
    print(f"HH_ACCESS_TOKEN={token}")
