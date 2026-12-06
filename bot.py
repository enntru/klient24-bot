"""
╔══════════════════════════════════════════════════════════╗
║  КЛИЕНТ24/7 — демо-бот для портфолио                     ║
║  Бот-визитка: приём заявок 24/7 + админ-панель           ║
╚══════════════════════════════════════════════════════════╝

Точка входа: создаёт бота, подключает обработчики и запускает опрос (polling).
Запуск: python bot.py  (или кнопка Run в PyCharm)
"""
import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

import handlers.admin
import handlers.common
import handlers.lead
import handlers.misc
from config import ADMIN_ID, BOT_TOKEN
from database import init_db


async def main() -> None:
    if not BOT_TOKEN:
        print("❌ Не задан BOT_TOKEN.")
        print("   1) Скопируй .env.example → .env")
        print("   2) Получи токен у @BotFather в Telegram")
        print("   3) Вставь токен в файл .env")
        return

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )

    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher()

    # Порядок важен: сначала конкретные обработчики, misc — последним
    dp.include_router(handlers.common.router)   # меню и разделы
    dp.include_router(handlers.lead.router)     # воронка заявки
    dp.include_router(handlers.admin.router)    # панель владельца
    dp.include_router(handlers.misc.router)     # фолбэки

    init_db()  # создаёт leads.db, если файла ещё нет

    await bot.delete_webhook(drop_pending_updates=True)
    logging.info("Бот запущен! Админ-ID: %s", ADMIN_ID or "не задан (уведомления выключены)")
    print("✅ Бот работает. Остановить: Ctrl+C в консоли / кнопка Stop в PyCharm")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
