import re
from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message
from app.keyboards import main_menu
from app.db import (add_transaction, finance_summary, add_task, list_tasks, complete_task,
                    add_wish, list_wishes, add_grade, list_grades, grade_averages,
                    add_deposit, list_deposits)

router = Router()
AMOUNT_RE = re.compile(r"(?<!\\d)(\\d+(?:[.,]\\d{1,2})?)(?!\\d)")

def money(text: str):
    m = AMOUNT_RE.search(text.replace(" ", ""))
    return float(m.group(1).replace(",", ".")) if m else None

@router.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "Привет! Я Sigma Tax — твой персональный помощник.\n"
        "Выбирай раздел кнопками или напиши команду обычными словами.\n\n"
        "Примеры: «задача: купить тетради», «оценка математика 5», "
        "«хочу MacBook за 95000», «купил продукты на 850 рублей».",
        reply_markup=main_menu())

@router.message(Command("help"))
async def help_command(message: Message):
    await message.answer(
        "Команды сейчас:\n"
        "• задача: название — добавить задачу\n"
        "• готово 3 — отметить задачу №3\n"
        "• оценка математика 5 — сохранить оценку\n"
        "• хочу MacBook за 95000 — сохранить желание и цель\n"
        "• мне подарили 2000 рублей — доход\n"
        "• купил продукты на 850 рублей — расход\n"
        "• положил 20000 рублей на вклад — перевод, не расход")

@router.message(F.text == "📋 Мои задачи")
async def tasks_menu(message: Message, db_path: str):
    rows = await list_tasks(db_path, message.from_user.id)
    if not rows:
        await message.answer("Задач пока нет. Добавь: задача: купить тетради")
        return
    await message.answer("\n".join(f"{'✅' if done else '⬜'} №{tid}: {title}" for tid,title,done in rows))

@router.message(F.text == "⭐ Мои желания")
async def wishes_menu(message: Message, db_path: str):
    rows = await list_wishes(db_path, message.from_user.id)
    if not rows:
        await message.answer("Список пуст. Например: хочу MacBook за 95000")
        return
    await message.answer("\n".join(f"⭐ {title}" + (f" — цель {amount:.0f} ₽" if amount else "") for title,amount in rows))

@router.message(F.text == "📚 Моя учёба")
async def study_menu(message: Message, db_path: str):
    rows = await grade_averages(db_path, message.from_user.id)
    if not rows:
        await message.answer("Оценок пока нет. Добавь: оценка математика 5")
        return
    await message.answer("Средние оценки:\n" + "\n".join(f"{subject}: {avg:.2f} ({count} оценок)" for subject,avg,count in rows))

@router.message(F.text == "🏦 Мои вклады")
async def deposits_menu(message: Message, db_path: str):
    rows = await list_deposits(db_path, message.from_user.id)
    if not rows:
        await message.answer("Вкладов пока нет. В следующем этапе добавлю безопасную форму записи вклада.")
        return
    await message.answer("\n".join(f"{bank}: {principal:.0f} ₽, {rate:.2f}% годовых, {months} мес." for bank,principal,rate,months in rows))

@router.message(F.text.in_({"💰 Мои финансы", "📊 Аналитика"}))
async def finances(message: Message, db_path: str):
    income, refunds, expense = await finance_summary(db_path, message.from_user.id)
    await message.answer(f"Финансы\nДоходы: {income:.2f} ₽\nВозвраты: {refunds:.2f} ₽\nРасходы: {expense:.2f} ₽\nБаланс: {income+refunds-expense:.2f} ₽")

@router.message(F.text == "➕ Доходы")
async def income_hint(message: Message):
    await message.answer("Напиши: мне подарили 2000 рублей")

@router.message(F.text == "➖ Расходы")
async def expense_hint(message: Message):
    await message.answer("Напиши: купил продукты на 850 рублей")

@router.message(F.text == "🛍 Мои покупки")
async def purchases_hint(message: Message):
    await message.answer("Список покупок и сравнение предложений подключу следующим модулем.")

@router.message(F.text == "🎬 Кино и отдых")
async def leisure_hint(message: Message):
    await message.answer("Поиск кино, трейлеров и билетов подключу отдельным модулем.")

@router.message(F.text)
async def natural_message(message: Message, db_path: str):
    raw = (message.text or "").strip()
    low = raw.lower().replace("ё", "е")
    uid = message.from_user.id

    if low.startswith("задача:"):
        title = raw.split(":",1)[1].strip()
        if title:
            await add_task(db_path,uid,title)
            await message.answer(f"Добавил задачу: {title}")
        else:
            await message.answer("Напиши название после двоеточия.")
        return

    if low.startswith("готово "):
        try:
            task_id = int(low.split()[1])
            ok = await complete_task(db_path,uid,task_id)
            await message.answer("Отметил выполненной ✅" if ok else "Не нашёл такую задачу.")
        except (ValueError, IndexError):
            await message.answer("Формат: готово 3")
        return

    if low.startswith("оценка "):
        parts = raw.split()
        if len(parts) >= 3:
            try:
                grade = float(parts[-1].replace(",","."))
                subject = " ".join(parts[1:-1])
                if 1 <= grade <= 5:
                    await add_grade(db_path,uid,subject,grade)
                    await message.answer(f"Сохранил: {subject} — {grade:g}.")
                else:
                    await message.answer("Оценка должна быть от 1 до 5.")
            except ValueError:
                await message.answer("Формат: оценка математика 5")
        else:
            await message.answer("Формат: оценка математика 5")
        return

    if low.startswith("хочу "):
        amount = money(raw)
        title = re.sub(r"\\s+за\\s+\\d+(?:[.,]\\d{1,2})?", "", raw[5:], flags=re.I).strip()
        await add_wish(db_path,uid,title,amount)
        await message.answer(f"Добавил желание: {title}" + (f" (цель {amount:.0f} ₽)" if amount else ""))
        return

    amount = money(raw)
    if amount is not None:
        if any(w in low for w in ("подарили","получил","получила","зарплат","доход","заработал","заработала")):
            kind,category = "income","доход"
        elif any(w in low for w in ("вернули","возврат","вернул")):
            kind,category = "refund","возврат"
        elif any(w in low for w in ("вклад","положил на счет","перевел себе")):
            kind,category = "transfer","перевод между своими счетами"
        elif any(w in low for w in ("купил","купила","оплатил","оплатила","потратил","потратила","расход")):
            kind = "expense"
            category = "продукты" if any(w in low for w in ("продукт","магазин","еда")) else "покупка"
        else:
            kind = None
        if kind:
            await add_transaction(db_path,uid,kind,amount,category,raw)
            names = {"income":"доход","expense":"расход","refund":"возврат","transfer":"перевод на свой вклад/счёт"}
            await message.answer(f"Записал {names[kind]}: {amount:.2f} ₽. Категория: {category}.")
            return

    await message.answer("Пока не распознал команду. Нажми /help — там примеры того, что уже умею.")
