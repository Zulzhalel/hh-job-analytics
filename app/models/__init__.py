"""ORM-модели приложения."""

from app.models.city import City
from app.models.employer import Employer
from app.models.salary import Salary
from app.models.skill import Skill
from app.models.vacancy import Vacancy, vacancy_skills

__all__ = ["City", "Employer", "Salary", "Skill", "Vacancy", "vacancy_skills"]
