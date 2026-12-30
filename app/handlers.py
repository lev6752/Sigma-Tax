import re
from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from app.keyboards import main_menu
from app.intent_router import route_intent
from app.calculations import simple_interest
from app.db import (
    add_transaction, finance_summary, add_task, list_tasks, complete_task,
    add_wish, list_wishes, add_grade, grade_averages, add_deposit, list_deposits,
    save_pending_finance, confirm_pending_finance, cancel_pending_finance,
    add_purchase, list_purchases,
)

router = Router()
FINANCE_CONFIRM = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="✅ Подтвердить запись", callback_data="finance:confirm")],
    [InlineKeyboardButton(text="Отмена", callback_data="finance:cancel")],
])
AMOUNT_RE = re.compile(r"(?<!\d)(\d+(?:[.,]\d{1,2})?)(?!\d)")

def money(text: str):
    matches = list(AMOUNT_RE.finditer(text))
    return float(matches[-1].group(1).replace(",", ".")) if matches else None

@router.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "Привет! Я Sigma Tax — твой персональный помощник.\n"
        "Выбирай раздел кнопками или пиши обычными словами.\n\n"
        "Примеры: задача: купить тетради; оценка математика 5; "
        "хочу MacBook за 95000; вклад Сбербанк 100000 14 6.",
        reply_markup=main_menu(),
    )

@router.message(Command("help"))
@router.message(F.text == "❓ Помощь")
async def help_command(message: Message):
    await message.answer(
        "Доступные команды:\n"
        "• задача: название — добавить задачу\n"
        "• готово 3 — отметить задачу №3\n"
        "• оценка математика 5 — сохранить оценку\n"
        "• хочу MacBook за 95000 — сохранить желание\n"
        "• мне подарили 2000 рублей — предложить доход\n"
        "• купил продукты на 850 рублей — предложить расход\n"
        "• вклад Сбербанк 100000 14 6 — сумма, ставка %, срок в месяцах\n"
        "• положил 20000 рублей на вклад — предложить перевод"
    )

@router.message(F.text == "🏠 Главное меню")
async def home_menu(message: Message):
    await message.answer("Главное меню Sigma Tax. Выбирай нужный раздел:", reply_markup=main_menu())

@router.message(F.text == "📋 Мои задачи")
async def tasks_menu(message: Message, db_path: str):
    rows = await list_tasks(db_path, message.from_user.id)
    if not rows:
        await message.answer("Задач пока нет. Добавь: задача: купить тетради")
        return
    await message.answer("\n".join(f"{'✅' if done else '⬜'} №{tid}: {title}" for tid, title, done in rows))

@router.message(F.text == "⭐ Мои желания")
async def wishes_menu(message: Message, db_path: str):
    rows = await list_wishes(db_path, message.from_user.id)
    if not rows:
        await message.answer("Список пуст. Например: хочу MacBook за 95000")
        return
    await message.answer("\n".join(f"⭐ {title}" + (f" — цель {amount:.0f} ₽" if amount else "") for title, amount in rows))

@router.message(F.text == "📚 Моя учёба")
async def study_menu(message: Message, db_path: str):
    rows = await grade_averages(db_path, message.from_user.id)
    if not rows:
        await message.answer("Оценок пока нет. Добавь: оценка математика 5")
        return
    await message.answer("Средние оценки:\n" + "\n".join(f"{subject}: {avg:.2f} ({count} оценок)" for subject, avg, count in rows))

@router.message(F.text == "🏦 Мои вклады")
async def deposits_menu(message: Message, db_path: str):
    rows = await list_deposits(db_path, message.from_user.id)
    if not rows:
        await message.answer("Вкладов пока нет. Добавь: вклад Сбербанк 100000 14 6")
        return
    lines = []
    for bank, principal, rate, months in rows:
        interest = simple_interest(principal, rate, months)
        lines.append(f"{bank}: {principal:.0f} ₽, {rate:.2f}% годовых, {months} мес.\nОриентировочный доход без капитализации: {interest:.2f} ₽")
    await message.answer("\n\n".join(lines))

@router.message(F.text.in_({"💰 Мои финансы", "📊 Аналитика"}))
async def finances(message: Message, db_path: str):
    income, refunds, expense = await finance_summary(db_path, message.from_user.id)
    await message.answer(
        f"Финансы\nДоходы: {income:.2f} ₽\nВозвраты: {refunds:.2f} ₽\n"
        f"Расходы: {expense:.2f} ₽\nБаланс: {income + refunds - expense:.2f} ₽"
    )

@router.message(F.text == "➕ Доходы")
async def income_hint(message: Message):
    await message.answer("Напиши: мне подарили 2000 рублей")

@router.message(F.text == "➖ Расходы")
async def expense_hint(message: Message):
    await message.answer("Напиши: купил продукты на 850 рублей")

@router.message(F.text == "🛍 Мои покупки")
async def purchases_menu(message: Message, db_path: str):
    rows = await list_purchases(db_path, message.from_user.id)
    if not rows:
        await message.answer("Покупок пока нет. Добавь: покупка Наушники за 2500")
        return
    lines = [
        f"🛍 {title}" + (f" — {price:.2f} ₽" if price is not None else "")
        + (f" ({notes})" if notes else "")
        for title, price, notes, created_at in rows
    ]
    await message.answer("Последние покупки:\n" + "\n".join(lines))

@router.message(F.text == "🎬 Кино и отдых")
async def leisure_hint(message: Message):
    await message.answer("Раздел кино подготовлен. Афишу и билеты подключу следующим модулем.")

@router.callback_query(F.data == "finance:confirm")
async def confirm_finance(callback: CallbackQuery, db_path: str):
    pending = await confirm_pending_finance(db_path, callback.from_user.id)
    if not pending:
        await callback.answer("Запись уже обработана или устарела.", show_alert=True)
        return
    kind, amount, category, note = pending
    names = {"income": "доход", "expense": "расход", "refund": "возврат", "transfer": "перевод"}
    await callback.message.edit_text(f"Сохранил {names[kind]}: {amount:.2f} ₽. Категория: {category}.")
    await callback.answer("Запись сохранена")

@router.callback_query(F.data == "finance:cancel")
async def cancel_finance(callback: CallbackQuery, db_path: str):
    await cancel_pending_finance(db_path, callback.from_user.id)
    await callback.message.edit_text("Финансовая запись отменена.")
    await callback.answer()

@router.message(F.text)
async def natural_message(message: Message, db_path: str):
    raw = (message.text or "").strip()
    low = raw.lower().replace("ё", "е")
    uid = message.from_user.id

    if low.startswith("покупка "):
        amount = money(raw)
        title = re.sub(r"\s+за\s+\d+(?:[.,]\d{1,2})?", "", raw[7:], flags=re.I).strip()
        if not title:
            await message.answer("Формат: покупка Наушники за 2500")
            return
        await add_purchase(db_path, uid, title, amount)
        await message.answer(f"Добавил покупку: {title}" + (f" — {amount:.2f} ₽" if amount is not None else ""))
        return

    if low.startswith("задача:"):
        title = raw.split(":", 1)[1].strip()
        if title:
            await add_task(db_path, uid, title)
            await message.answer(f"Добавил задачу: {title}")
        else:
            await message.answer("Напиши название после двоеточия.")
        return

    if low.startswith("готово "):
        try:
            task_id = int(low.split()[1])
            ok = await complete_task(db_path, uid, task_id)
            await message.answer("Отметил выполненной ✅" if ok else "Не нашёл такую задачу.")
        except (ValueError, IndexError):
            await message.answer("Формат: готово 3")
        return

    if low.startswith("оценка "):
        parts = raw.split()
        if len(parts) < 3:
            await message.answer("Формат: оценка математика 5")
            return
        try:
            grade = float(parts[-1].replace(",", "."))
        except ValueError:
            await message.answer("Формат: оценка математика 5")
            return
        subject = " ".join(parts[1:-1]).strip()
        if not 1 <= grade <= 5 or not subject:
            await message.answer("Укажи предмет и оценку от 1 до 5.")
            return
        await add_grade(db_path, uid, subject, grade)
        await message.answer(f"Сохранил: {subject} — {grade:g}.")
        return

    if low.startswith("хочу "):
        amount = money(raw)
        title = re.sub(r"\s+за\s+\d+(?:[.,]\d{1,2})?", "", raw[5:], flags=re.I).strip()
        if title:
            await add_wish(db_path, uid, title, amount)
            await message.answer(f"Добавил желание: {title}" + (f" (цель {amount:.0f} ₽)" if amount else ""))
        else:
            await message.answer("Напиши, чего хочешь.")
        return

    if low.startswith("вклад "):
        parts = raw.split()
        if len(parts) < 5:
            await message.answer("Формат: вклад Банк 100000 14 6\nЭто банк, сумма ₽, ставка % годовых, срок в месяцах.")
            return
        try:
            months = int(parts[-1])
            rate = float(parts[-2].replace(",", "."))
            principal = float(parts[-3].replace(",", "."))
        except ValueError:
            await message.answer("Формат: вклад Банк 100000 14 6")
            return
        bank = " ".join(parts[1:-3]).strip()
        if not bank or principal <= 0 or rate < 0 or months <= 0 or months > 1200:
            await message.answer("Проверь банк, сумму, ставку и срок.")
            return
        await add_deposit(db_path, uid, bank, principal, rate, months)
        estimated = simple_interest(principal, rate, months)
        await message.answer(
            f"Сохранил вклад: {bank}, {principal:.2f} ₽, {rate:.2f}% годовых, {months} мес.\n"
            f"Ориентировочный доход без капитализации: {estimated:.2f} ₽.\n"
            "Это упрощённая оценка, не предложение банка и не расчёт налога."
        )
        return

    amount = money(raw)
    if amount is not None:
        if any(w in low for w in ("подарили", "получил", "получила", "зарплат", "доход", "заработал", "заработала")):
            kind, category = "income", "доход"
        elif any(w in low for w in ("вернули", "возврат", "вернул")):
            kind, category = "refund", "возврат"
        elif any(w in low for w in ("вклад", "положил на счет", "перевел себе")):
            kind, category = "transfer", "перевод между своими счетами"
        elif any(w in low for w in ("купил", "купила", "оплатил", "оплатила", "потратил", "потратила", "расход")):
            kind = "expense"
            category = "продукты" if any(w in low for w in ("продукт", "магазин", "еда")) else "покупка"
        else:
            kind = None
        if kind:
            await save_pending_finance(db_path, uid, kind, amount, category, raw)
            names = {"income": "доход", "expense": "расход", "refund": "возврат", "transfer": "перевод на свой вклад/счёт"}
            await message.answer(
                f"Проверь запись:\nТип: {names[kind]}\nСумма: {amount:.2f} ₽\nКатегория: {category}\nСохранить?",
                reply_markup=FINANCE_CONFIRM,
            )
            return

    intent = route_intent(raw)
    if intent:
        await message.answer(f"Похоже, это раздел «{intent.name}». {intent.hint}\nПока я умею распознавать направление запроса; внешние поиски и действия подключаются отдельно.")
        return
    await message.answer("Пока не распознал команду. Нажми /help — там примеры доступных команд.")
