"""Настройки бота. Все секреты читаются из файла .env — его никто не видит, кроме тебя."""
import os
from pathlib import Path

from dotenv import load_dotenv

# Папка, где лежит проект (от неё ищем .env и базу leads.db)
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

# Токен от @BotFather (обязательно)
BOT_TOKEN = os.getenv("BOT_TOKEN", "").strip()


def _to_int(value: str) -> int:
    """Безопасно превращает строку в число (пустое/кривое значение → 0)."""
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


# Твой Telegram ID — на него приходят уведомления о заявках
ADMIN_ID = _to_int(os.getenv("ADMIN_ID", "0"))

# Твой ник без @ — для кнопки «Связаться с автором»
OWNER_USERNAME = os.getenv("OWNER_USERNAME", "").strip().lstrip("@")

# Название бота, которое видят посетители
BRAND = os.getenv("BRAND", "Клиент24/7")
