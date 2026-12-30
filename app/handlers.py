import re
from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message
from app.keyboards import main_menu
from app.db import add_transaction, finance_summary

router = Router()
AMOUNT_RE = re.compile(r"(?<!\d)(\d+(?:[.,]\d{1,2})?)(?!\d)")

def parse_money_message(text: str):
    value = text.lower().replace("ё", "е")
    match = AMOUNT_RE.search(value)
    if not match:
        return None
    amount = float(match.group(1).replace(",", "."))
    if amount <= 0:
        return None
    if any(w in value for w in ("подарили", "получил", "получила", "зарплат", "доход", "заработал", "заработала")):
        return "income", amount, "доход"
    if any(w in value for w in ("вернули", "возврат", "вернул")):
        return "refund", amount, "возврат"
    if any(w in value for w in ("вклад", "положил на счет", "перевел себе")):
        return "transfer", amount, "перевод на собственный счёт/вклад"
    if any(w in value for w in ("купил", "купила", "оплатил", "оплатила", "потратил", "потратила", "расход")):
        category = "продукты" if any(w in value for w in ("продукт", "магазин", "еда")) else "покупка"
        return "expense", amount, category
    return None

@router.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "Привет! Я Sigma Tax — твой персональный помощник. Сейчас запускаю базовые функции: меню и учёт финансов.\n\n"
        "Например: «Купил продукты на 850 рублей» или «Мне подарили 2000 рублей».",
        reply_markup=main_menu(),
    )

@router.message(Command("help"))
async def help_command(message: Message):
    await message.answer(
        "Примеры записей:\n"
        "• Купил продукты на 850 рублей\n• Мне подарили 2000 рублей\n"
        "• Положил 20000 рублей на вклад (это перевод, не расход)."
    )

@router.message(F.text.in_({"💰 Мои финансы", "📊 Аналитика"}))
async def finances(message: Message, db_path: str):
    income, expense = await finance_summary(db_path, message.from_user.id)
    await message.answer(
        f"Финансы\nДоходы и возвраты: {income:.2f} ₽\nРасходы: {expense:.2f} ₽\n"
        f"Баланс по записанным операциям: {income-expense:.2f} ₽"
    )

@router.message(F.text == "➕ Доходы")
async def income_hint(message: Message):
    await message.answer("Напиши: «Мне подарили 2000 рублей» или «Получил зарплату 30000 рублей».")

@router.message(F.text == "➖ Расходы")
async def expense_hint(message: Message):
    await message.answer("Напиши: «Купил продукты на 850 рублей».")

@router.message(F.text == "📋 Мои задачи")
async def tasks_hint(message: Message):
    await message.answer("Раздел задач создан в базе. Следующим этапом добавлю управление задачами.")

@router.message(F.text == "⭐ Мои желания")
async def wishes_hint(message: Message):
    await message.answer("Раздел желаний создан в базе. Можно будет сохранять цели и суммы.")

@router.message(F.text == "🛍 Мои покупки")
async def purchases_hint(message: Message):
    await message.answer("Здесь будет список покупок и сравнение предложений.")

@router.message(F.text == "🏦 Мои вклады")
async def deposits_hint(message: Message):
    await message.answer("Здесь будет реестр вкладов и расчёт процентов.")

@router.message(F.text == "📚 Моя учёба")
async def study_hint(message: Message):
    await message.answer("Здесь будут оценки, средний балл и динамика.")

@router.message(F.text == "🎬 Кино и отдых")
async def leisure_hint(message: Message):
    await message.answer("Здесь будут новинки кино, трейлеры и билеты.")

@router.message(F.text)
async def natural_message(message: Message, db_path: str):
    parsed = parse_money_message(message.text or "")
    if parsed:
        kind, amount, category = parsed
        await add_transaction(db_path, message.from_user.id, kind, amount, category, message.text or "")
        labels = {"income":"доход", "expense":"расход", "transfer":"перевод на собственный вклад/счёт", "refund":"возврат"}
        await message.answer(f"Записал: {labels[kind]} {amount:.2f} ₽. Категория: {category}.")
        return
    await message.answer("Сообщение получил. Пока доступны простые записи финансов и меню разделов. Остальные функции добавим поэтапно.")
