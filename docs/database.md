# База данных

## Схема

```
employers ─────────┐
  id PK            │ 1:N
  hh_id UNIQUE     │
  name             ▼
  url           vacancies ───────────────┐
  ...             id PK                  │ 1:1
                  hh_id UNIQUE           ▼
cities ───────┐   name                salaries
  id PK       │   description           id PK
  hh_id       │   experience            salary_from
  name        │   employment            salary_to
              └── employer_id FK        currency
                  city_id FK            gross
                  published_at          vacancy_id FK UNIQUE
                  search_query
                       │ N:M
                       ▼
               vacancy_skills (vacancy_id FK, skill_id FK)
                       │
                  skills ─┘
                    id PK
                    name UNIQUE
```

## Связи

| Связь | Тип | Каскад |
|---|---|---|
| Vacancy → Employer | N:1 | `SET NULL` при удалении работодателя |
| Vacancy → City | N:1 | `SET NULL` при удалении города |
| Vacancy → Salary | 1:1 | `CASCADE` |
| Vacancy ↔ Skill | N:M через `vacancy_skills` | `CASCADE` |

## Дедупликация

Уникальные ключи — внешние идентификаторы HH.ru (`hh_id`) и имя навыка.
Повторный сбор выполняет `upsert`: существующие записи обновляются.

## Миграции

Схемой управляет Alembic:

```bash
alembic upgrade head              # применить миграции
alembic revision --autogenerate -m "add column"  # создать новую
alembic downgrade -1              # откатить одну
```

URL подключения миграции берут из настроек приложения (`.env`), см. `alembic/env.py`.
В dev-режиме (`DEBUG=true`) таблицы дополнительно создаются через `init_db()`
при старте приложения — это удобно для локальных экспериментов, но в production
источником правды являются миграции.
