"""Rule-based intent routing for the Sigma Tax MVP.

This module classifies a message only; it does not execute tools or grant
permissions. Explicit command handlers remain responsible for actual actions.
"""
from dataclasses import dataclass


@dataclass(frozen=True)
class Intent:
    name: str
    confidence: str
    hint: str


_RULES = (
    ("study", ("оценка", "урок", "домашн", "дз", "учеб", "предмет")),
    ("tasks", ("задач", "напомни", "сделать", "список дел", "мои дела", "план")),
    ("shopping", ("найди товар", "сравни цены", "купить", "маркетплейс", "отзывы")),
    ("travel", ("билет", "авиабилет", "отель", "гостиниц", "поездк", "путешеств")),
    ("leisure", ("фильм", "кино", "трейлер", "афиша", "театр")),
    ("finance", ("деньг", "расход", "доход", "подарили", "зарплат", "потрат", "купил", "вернули", "вклад")),
)


def route_intent(message: str) -> Intent | None:
    """Return the first matching high-level intent, or None for unknown text."""
    normalized = " ".join(message.lower().replace("ё", "е").split())
    if not normalized:
        return None
    for name, phrases in _RULES:
        if any(phrase in normalized for phrase in phrases):
            hints = {
                "study": "Раздел «Моя учёба»: например, «оценка математика 5».",
                "tasks": "Раздел «Мои задачи»: например, «задача: купить тетради».",
                "shopping": "Раздел покупок: напиши, какой товар и бюджет сравнить.",
                "travel": "Раздел путешествий: напиши город отправления, направление и даты.",
                "leisure": "Раздел «Кино и отдых»: напиши город и что хочешь посмотреть.",
                "finance": "Раздел финансов: укажи сумму и назначение; перед сохранением бот попросит подтверждение.",
            }
            return Intent(name=name, confidence="keyword", hint=hints[name])
    return None
