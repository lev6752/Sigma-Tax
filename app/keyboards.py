from aiogram.types import ReplyKeyboardMarkup, KeyboardButton

MENU = [
    ["📋 Мои задачи", "⭐ Мои желания"],
    ["🛍 Мои покупки", "💰 Мои финансы"],
    ["➕ Доходы", "➖ Расходы"],
    ["🏦 Мои вклады", "📊 Аналитика"],
    ["📚 Моя учёба", "🎬 Кино и отдых"],
    ["🏠 Главное меню", "❓ Помощь"],
]


def main_menu() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=item) for item in row] for row in MENU],
        resize_keyboard=True,
        input_field_placeholder="Напиши Jarvis, что нужно сделать…",
    )
