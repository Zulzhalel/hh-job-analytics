"""Константы приложения: отслеживаемые технологии и справочники HH.ru."""

# Технологии, частоту которых приложение отслеживает в вакансиях.
# Порядок важен: отображается в аналитике и на графиках.
TRACKED_TECHNOLOGIES: list[str] = [
    "Python",
    "FastAPI",
    "Django",
    "Flask",
    "Docker",
    "Kubernetes",
    "PostgreSQL",
    "Redis",
    "Kafka",
    "RabbitMQ",
    "Git",
    "Linux",
    "AWS",
    "CI/CD",
    "Docker Compose",
    "SQL",
    "Pandas",
    "NumPy",
    "Scikit-learn",
    "TensorFlow",
    "PyTorch",
]

# Алиасы технологий → каноническое название (для нормализации навыков
# и поиска упоминаний в тексте вакансий).
TECHNOLOGY_ALIASES: dict[str, str] = {
    "python": "Python",
    "python3": "Python",
    "fastapi": "FastAPI",
    "fast api": "FastAPI",
    "django": "Django",
    "flask": "Flask",
    "docker": "Docker",
    "docker-compose": "Docker Compose",
    "docker compose": "Docker Compose",
    "kubernetes": "Kubernetes",
    "k8s": "Kubernetes",
    "postgresql": "PostgreSQL",
    "postgres": "PostgreSQL",
    "redis": "Redis",
    "kafka": "Kafka",
    "apache kafka": "Kafka",
    "rabbitmq": "RabbitMQ",
    "rabbit mq": "RabbitMQ",
    "git": "Git",
    "linux": "Linux",
    "aws": "AWS",
    "amazon web services": "AWS",
    "ci/cd": "CI/CD",
    "cicd": "CI/CD",
    "ci cd": "CI/CD",
    "sql": "SQL",
    "pandas": "Pandas",
    "numpy": "NumPy",
    "scikit-learn": "Scikit-learn",
    "scikit learn": "Scikit-learn",
    "sklearn": "Scikit-learn",
    "tensorflow": "TensorFlow",
    "pytorch": "PyTorch",
    "torch": "PyTorch",
}

# Справочник опыта работы HH.ru: код → человекочитаемое название.
EXPERIENCE_LABELS: dict[str, str] = {
    "noExperience": "Нет опыта",
    "between1And3": "1–3 года",
    "between3And6": "3–6 лет",
    "moreThan6": "Более 6 лет",
}

# Справочник типов занятости.
EMPLOYMENT_LABELS: dict[str, str] = {
    "full": "Полная занятость",
    "part": "Частичная занятость",
    "project": "Проектная работа",
    "volunteer": "Волонтёрство",
    "probation": "Стажировка",
}

# Справочник графиков работы.
SCHEDULE_LABELS: dict[str, str] = {
    "fullDay": "Полный день",
    "shift": "Сменный график",
    "flexible": "Гибкий график",
    "remote": "Удалённая работа",
    "flyInFlyOut": "Вахтовый метод",
}
