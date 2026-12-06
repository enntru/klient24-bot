"""Все кнопки бота собраны здесь. Callback-data — короткие латинские строки
(лимит Telegram: 64 байта), ключи категорий хранятся в texts.CATEGORIES.
"""
from aiogram.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    KeyboardButton,
    ReplyKeyboardMarkup,
)

import texts as t
from config import OWNER_USERNAME


def main_menu() -> InlineKeyboardMarkup:
    """Главное меню — витрина демо."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t.BTN_LEAD, callback_data="lead:start")],
            [
                InlineKeyboardButton(text=t.BTN_HOW, callback_data="menu:how"),
                InlineKeyboardButton(text=t.BTN_PRICE, callback_data="menu:price"),
            ],
            [InlineKeyboardButton(text=t.BTN_CONTACT, callback_data="menu:contact")],
        ]
    )


def home() -> InlineKeyboardMarkup:
    """Кнопка возврата в главное меню."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t.BTN_HOME, callback_data="menu:main")]
        ]
    )


def name_kb(first: str) -> InlineKeyboardMarkup | None:
    """Шаг 1: взять имя из профиля или ввести своё. Если имени нет — None."""
    if not first:
        return None
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=f"✅ Использовать «{first}»", callback_data="name:use")],
            [InlineKeyboardButton(text=t.BTN_TYPE_NAME, callback_data="name:type")],
        ]
    )


def phone_reply() -> ReplyKeyboardMarkup:
    """Шаг 2: кнопка-запрос контакта (подтягивает номер одним нажатием)."""
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=t.BTN_PHONE, request_contact=True)]],
        resize_keyboard=True,
        one_time_keyboard=True,
    )


def category() -> InlineKeyboardMarkup:
    """Шаг 3: тема обращения."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text=t.CATEGORIES["record"], callback_data="cat:record"),
                InlineKeyboardButton(text=t.CATEGORIES["question"], callback_data="cat:question"),
            ],
            [
                InlineKeyboardButton(text=t.CATEGORIES["coop"], callback_data="cat:coop"),
                InlineKeyboardButton(text=t.CATEGORIES["other"], callback_data="cat:other"),
            ],
        ]
    )


def comment() -> InlineKeyboardMarkup:
    """Шаг 4: пропустить комментарий."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t.BTN_SKIP_COMMENT, callback_data="comment:skip")]
        ]
    )


def confirm() -> InlineKeyboardMarkup:
    """Финал: отправить / заново / отменить."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text=t.BTN_SEND, callback_data="lead:send")],
            [
                InlineKeyboardButton(text=t.BTN_AGAIN, callback_data="lead:restart"),
                InlineKeyboardButton(text=t.BTN_CANCEL, callback_data="lead:cancel"),
            ],
        ]
    )


def contact_block() -> InlineKeyboardMarkup:
    """Контактная карточка: ссылка на Telegram автора (если задана) + домой."""
    rows = []
    if OWNER_USERNAME:
        rows.append(
            [InlineKeyboardButton(text="✉️ Написать в Telegram", url=f"https://t.me/{OWNER_USERNAME}")]
        )
    rows.append([InlineKeyboardButton(text=t.BTN_HOME, callback_data="menu:main")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def admin_lead(lead_id: int) -> InlineKeyboardMarkup:
    """Кнопка в уведомлении админу: отметить заявку принятой."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="✅ Отметить принятой", callback_data=f"adm:done:{lead_id}")]
        ]
    )


def admin_stats() -> InlineKeyboardMarkup:
    """Кнопка обновления статистики."""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🔄 Обновить", callback_data="adm:stats")]
        ]
    )
