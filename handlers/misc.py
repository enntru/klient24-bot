"""Фолбэки — подключаются ПОСЛЕДНИМИ (порядок роутеров в bot.py).

Любая кнопка, на которую не нашлось обработчика, просто убирает «часики»,
а непонятный текст получает вежливый ответ вместо игнорирования.
"""
from aiogram import Router
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

import texts as t

router = Router()


@router.callback_query()
async def any_callback(cb: CallbackQuery):
    await cb.answer()


@router.message()
async def any_message(msg: Message, state: FSMContext):
    # Если активна форма (state) — молчим: шаги разбираются в lead.py
    if await state.get_state() is not None:
        return
    await msg.answer(t.not_understood())
