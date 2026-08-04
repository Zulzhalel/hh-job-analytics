# SQL-справочник

Полезные запросы для исследования базы напрямую (sqlite3 CLI, DBeaver и т.п.).

## Средняя зарплата по городам

```sql
SELECT c.name,
       COUNT(v.id)                          AS vacancies,
       ROUND(AVG((s.salary_from + s.salary_to) / 2.0)) AS avg_salary
FROM vacancies v
JOIN cities c   ON c.id = v.city_id
JOIN salaries s ON s.vacancy_id = v.id
GROUP BY c.id
ORDER BY vacancies DESC
LIMIT 15;
```

## Топ навыков

```sql
SELECT sk.name, COUNT(*) AS vacancies
FROM skills sk
JOIN vacancy_skills vs ON vs.skill_id = sk.id
GROUP BY sk.id
ORDER BY vacancies DESC
LIMIT 20;
```

## Зарплата по опыту работы

```sql
SELECT v.experience,
       COUNT(*)                          AS vacancies,
       ROUND(AVG((s.salary_from + s.salary_to) / 2.0)) AS avg_salary
FROM vacancies v
JOIN salaries s ON s.vacancy_id = v.id
WHERE v.experience IS NOT NULL
GROUP BY v.experience
ORDER BY avg_salary DESC;
```

## Вакансии без зарплаты по работодателям

```sql
SELECT e.name, COUNT(*) AS without_salary
FROM vacancies v
JOIN employers e ON e.id = v.employer_id
LEFT JOIN salaries s ON s.vacancy_id = v.id
WHERE s.id IS NULL
GROUP BY e.id
ORDER BY without_salary DESC;
```

## Динамика публикаций по неделям

```sql
SELECT strftime('%Y-%W', v.published_at) AS week,
       COUNT(*) AS vacancies
FROM vacancies v
WHERE v.published_at IS NOT NULL
GROUP BY week
ORDER BY week;
```
