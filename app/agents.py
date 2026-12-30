"""Controlled specialist-agent registry.

Agents are declarative profiles with explicit capability allowlists.
This module does not execute generated code or grant unrestricted access.
"""

AGENTS = {
    "finance": {
        "title": "Финансы",
        "description": "Личные доходы, расходы, возвраты и аналитика.",
        "capabilities": ["read_own_finance", "write_own_finance_after_confirmation"],
    },
    "study": {
        "title": "Учёба",
        "description": "Оценки, средний балл и помощь в обучении.",
        "capabilities": ["read_own_grades", "write_own_grades"],
    },
    "tasks": {
        "title": "Задачи",
        "description": "Личные задачи и цели.",
        "capabilities": ["read_own_tasks", "write_own_tasks"],
    },
    "shopping": {
        "title": "Покупки",
        "description": "Сравнение товаров и анализ отзывов.",
        "capabilities": ["public_product_search"],
    },
    "travel": {
        "title": "Путешествия",
        "description": "Поиск поездок и размещения.",
        "capabilities": ["public_travel_search"],
    },
    "leisure": {
        "title": "Кино и отдых",
        "description": "Афиша, фильмы и билеты.",
        "capabilities": ["public_event_search"],
    },
}

def get_agent(name: str) -> dict | None:
    """Return a copy of a known agent profile, never executable code."""
    profile = AGENTS.get(name)
    return dict(profile) if profile else None

def list_agents() -> list[dict]:
    return [{"name": name, **profile} for name, profile in AGENTS.items()]
