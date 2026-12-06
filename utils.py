"""Мелкие помощники, которые используются во многих файлах."""
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import InlineKeyboardMarkup, Message


async def safe_edit(message, text: str, reply_markup: InlineKeyboardMarkup | None = None):
    """
    Редактирует текст сообщения.
    Гасит безобидную ошибку «message is not modified», если пользователь
    нажал одну и ту же кнопку дважды, и не роняет бота.
    """
    try:
        await message.edit_text(text, reply_markup=reply_markup)
    except TelegramBadRequest:
        pass
