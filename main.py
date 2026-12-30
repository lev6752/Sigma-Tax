import asyncio
from aiogram import Bot, Dispatcher
from app.config import load_settings
from app.db import init_db
from app.handlers import router

async def main() -> None:
    settings = load_settings()
    await init_db(settings.database_path)
    bot = Bot(token=settings.bot_token)
    dp = Dispatcher()
    dp.include_router(router)
    dp["db_path"] = settings.database_path
    try:
        await dp.start_polling(bot)
    finally:
        await bot.session.close()

if __name__ == "__main__":
    asyncio.run(main())
