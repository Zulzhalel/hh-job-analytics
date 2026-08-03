"""Наполнение базы демонстрационными данными без обращения к API.

Полезно для локальной проверки дашборда, графиков и экспорта,
когда сети нет или не хочется ждать реальный сбор.
"""

import random
from datetime import UTC, datetime, timedelta

from app.core.logging import get_logger, setup_logging
from app.database.session import SessionLocal, init_db
from app.repositories.city import CityRepository
from app.repositories.employer import EmployerRepository
from app.repositories.skill import SkillRepository
from app.repositories.vacancy import VacancyRepository

logger = get_logger(__name__)

CITIES = [
    (1, "Москва"),
    (2, "Санкт-Петербург"),
    (3, "Екатеринбург"),
    (4, "Новосибирск"),
    (40, "Алматы"),
    (160, "Астана"),
]

EMPLOYERS = [
    (1740, "Яндекс"),
    (15478, "VK"),
    (3529, "Сбер"),
    (78638, "Т-Банк"),
    (2180, "Ozon"),
    (84585, "Avito"),
    (4934, "Kaspi.kz"),
    (1122462, "Kolesa.kz"),
]

SKILLS = [
    "Python",
    "FastAPI",
    "Django",
    "PostgreSQL",
    "Docker",
    "Kubernetes",
    "Redis",
    "Kafka",
    "SQL",
    "Git",
    "Linux",
    "CI/CD",
    "Pandas",
    "AWS",
]

QUERIES = ["Python", "Backend", "FastAPI", "Data Engineer"]

TITLES = [
    "Python-разработчик",
    "Backend Developer (FastAPI)",
    "Django Developer",
    "Data Engineer",
    "DevOps-инженер",
    "ML Engineer",
    "Senior Python Developer",
    "QA Engineer (automation)",
]

EXPERIENCE = ["Нет опыта", "От 1 года до 3 лет", "От 3 до 6 лет", "Более 6 лет"]
SCHEDULES = ["Удалённая работа", "Полный день", "Гибкий график"]


def seed(vacancies_count: int = 300) -> None:
    """Создаёт ``vacancies_count`` случайных вакансий в базе."""
    setup_logging("INFO")
    init_db()
    rng = random.Random(42)

    with SessionLocal() as session:
        cities = CityRepository(session)
        employers = EmployerRepository(session)
        skills = SkillRepository(session)
        vacancies = VacancyRepository(session)

        city_objs = [cities.get_or_create(hh_id, name)[0] for hh_id, name in CITIES]
        employer_objs = [
            employers.upsert({"hh_id": hh_id, "name": name, "trusted": rng.random() > 0.5})[0]
            for hh_id, name in EMPLOYERS
        ]
        skill_objs = {name: skills.get_or_create(name)[0] for name in SKILLS}

        base_date = datetime.now(UTC)
        for index in range(vacancies_count):
            title = rng.choice(TITLES)
            city = rng.choice(city_objs)
            salary_from = rng.randrange(80_000, 400_000, 10_000)
            chosen_skills = rng.sample(list(skill_objs.values()), k=rng.randint(2, 6))
            vacancies.upsert(
                {
                    "hh_id": 900_000_000 + index,
                    "name": f"{title} #{index}",
                    "description": f"Демо-описание вакансии «{title}».",
                    "alternate_url": f"https://hh.ru/vacancy/{900_000_000 + index}",
                    "experience": rng.choice(EXPERIENCE),
                    "employment": "Полная занятость",
                    "schedule": rng.choice(SCHEDULES),
                    "professional_role": "Программист, разработчик",
                    "search_query": rng.choice(QUERIES),
                    "published_at": base_date - timedelta(days=rng.randint(0, 90)),
                    "archived": False,
                    "employer": rng.choice(employer_objs),
                    "city": city,
                    "skills": chosen_skills,
                    "salary": {
                        "salary_from": salary_from,
                        "salary_to": salary_from + rng.randrange(20_000, 120_000, 10_000),
                        "currency": "RUR",
                        "gross": True,
                    },
                }
            )
        session.commit()

    logger.info("База наполнена %d демо-вакансиями", vacancies_count)


if __name__ == "__main__":
    seed()
