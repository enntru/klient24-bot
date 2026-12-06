"""Воронка сбора заявки (FSM): имя → телефон → тема → комментарий → подтверждение.

Каждый шаг — состояние из LeadForm; кнопки и тексты фильтруются по состоянию,
поэтому «догоревшие» кнопки из чужих шагов не срабатывают.
"""
import re

from aiogram import Bot, F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove

import database
import keyboards as kb
import texts as t
from config import ADMIN_ID
from utils import safe_edit

router = Router()


class LeadForm(StatesGroup):
    """Шаги формы заявки."""
    name = State()       # 1/4 — имя
    phone = State()      # 2/4 — телефон
    category = State()   # 3/4 — тема
    comment = State()    # 4/4 — комментарий
    confirm = State()    # финал — проверка и отправка


# Номер: убираем пробелы/дефисы/скобки и проверяем формат
_PHONE_CLEAN = re.compile(r"[\s\-()]")
_PHONE_OK = re.compile(r"\+?\d{10,15}")


def _norm_phone(raw: str) -> str | None:
    cleaned = _PHONE_CLEAN.sub("", raw.strip())
    return cleaned if _PHONE_OK.fullmatch(cleaned) else None


# ═══════════════ Шаг 1: имя ═══════════════

@router.callback_query(F.data == "lead:start")
async def lead_start(cb: CallbackQuery, state: FSMContext):
    """Кнопка «Оставить заявку» из любого места — (пере)запуск формы."""
    await state.clear()
    await state.set_state(LeadForm.name)
    first = cb.from_user.first_name or ""
    await safe_edit(cb.message, t.ask_name(first), kb.name_kb(first))
    await cb.answer()


@router.callback_query(LeadForm.name, F.data == "name:use")
async def name_use(cb: CallbackQuery, state: FSMContext):
    """Взять имя из профиля Telegram."""
    name = cb.from_user.first_name or "Клиент"
    await state.update_data(name=name)
    await state.set_state(LeadForm.phone)
    await safe_edit(cb.message, t.name_chosen(name), None)
    await cb.message.answer(t.ask_phone(), reply_markup=kb.phone_reply())
    await cb.answer()


@router.callback_query(LeadForm.name, F.data == "name:type")
async def name_type(cb: CallbackQuery, state: FSMContext):
    """Пользователь хочет ввести имя сам."""
    await safe_edit(cb.message, t.ask_name(""), None)
    await cb.answer()


@router.message(LeadForm.name, F.text)
async def name_text(msg: Message, state: FSMContext):
    name = msg.text.strip()
    if len(name) < 2:
        await msg.answer("Имя слишком короткое 🙂 Напишите ещё раз:")
        return
    await state.update_data(name=name[:60])
    await state.set_state(LeadForm.phone)
    await msg.answer(t.ask_phone(), reply_markup=kb.phone_reply())


@router.message(LeadForm.name)
async def name_wrong(msg: Message):
    """Сюда попадают не-текстовые сообщения (фото, стикеры и т.п.)."""
    await msg.answer(t.hint_name())


# ═══════════════ Шаг 2: телефон ═══════════════

async def _accept_phone(msg: Message, state: FSMContext, phone: str) -> None:
    await state.update_data(phone=phone)
    await state.set_state(LeadForm.category)
    await msg.answer(t.phone_accepted(), reply_markup=ReplyKeyboardRemove())
    await msg.answer(t.ask_category(), reply_markup=kb.category())


@router.message(LeadForm.phone, F.contact)
async def phone_contact(msg: Message, state: FSMContext):
    """Номер, отправленный кнопкой «Отправить мой номер»."""
    await _accept_phone(msg, state, msg.contact.phone_number)


@router.message(LeadForm.phone, F.text)
async def phone_text(msg: Message, state: FSMContext):
    """Номер, написанный текстом."""
    phone = _norm_phone(msg.text)
    if not phone:
        await msg.answer(t.wrong_phone())
        return
    await _accept_phone(msg, state, phone)


@router.message(LeadForm.phone)
async def phone_wrong(msg: Message):
    await msg.answer(t.hint_phone())


# ═══════════════ Шаг 3: тема ═══════════════

@router.callback_query(LeadForm.category, F.data.startswith("cat:"))
async def category_pick(cb: CallbackQuery, state: FSMContext):
    key = cb.data.split(":", 1)[1]
    if key not in t.CATEGORIES:
        await cb.answer()
        return
    await state.update_data(cat=key)
    await state.set_state(LeadForm.comment)
    await safe_edit(cb.message, t.ask_comment(), kb.comment())
    await cb.answer(t.CATEGORIES[key])


@router.message(LeadForm.category)
async def category_wrong(msg: Message):
    await msg.answer(t.hint_category())


# ═══════════════ Шаг 4: комментарий ═══════════════

async def _to_confirm(target, state: FSMContext) -> None:
    """Общий переход к экрану подтверждения (из колбэка или сообщения)."""
    await state.set_state(LeadForm.confirm)
    data = await state.get_data()
    text = t.confirm_text(data)
    markup = kb.confirm()
    if isinstance(target, CallbackQuery):
        await safe_edit(target.message, text, markup)
        await target.answer()
    else:
        await target.answer(text, reply_markup=markup)


@router.callback_query(LeadForm.comment, F.data == "comment:skip")
async def comment_skip(cb: CallbackQuery, state: FSMContext):
    await state.update_data(comment="")
    await _to_confirm(cb, state)


@router.message(LeadForm.comment, F.text)
async def comment_text(msg: Message, state: FSMContext):
    await state.update_data(comment=msg.text.strip()[:300])
    await _to_confirm(msg, state)


@router.message(LeadForm.comment)
async def comment_wrong(msg: Message):
    await msg.answer(t.hint_comment())


# ═══════════════ Финал: проверка и отправка ═══════════════

@router.callback_query(LeadForm.confirm, F.data == "lead:restart")
async def lead_restart(cb: CallbackQuery, state: FSMContext):
    """«Заново» — начать форму с начала."""
    await state.clear()
    await state.set_state(LeadForm.name)
    first = cb.from_user.first_name or ""
    await safe_edit(cb.message, t.ask_name(first), kb.name_kb(first))
    await cb.answer()


@router.callback_query(LeadForm.confirm, F.data == "lead:cancel")
async def lead_cancel(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await safe_edit(cb.message, t.cancelled(), kb.home())
    await cb.answer()


@router.callback_query(LeadForm.confirm, F.data == "lead:send")
async def lead_send(cb: CallbackQuery, state: FSMContext, bot: Bot):
    """Сохраняем заявку, показываем успех и шлём уведомление владельцу."""
    data = await state.get_data()
    cat_label = t.CATEGORIES.get(data.get("cat", ""), t.CATEGORIES["other"])

    lead_id = database.add_lead(
        user_id=cb.from_user.id,
        username=cb.from_user.username or "",
        name=data.get("name", ""),
        phone=data.get("phone", ""),
        category=cat_label,
        comment=data.get("comment", ""),
    )

    await state.clear()
    await safe_edit(cb.message, t.sent(data.get("name", "")), kb.home())
    await cb.answer("✅ Заявка отправлена!")

    # Уведомление админу (владельцу бота)
    if ADMIN_ID:
        try:
            await bot.send_message(
                ADMIN_ID,
                t.admin_lead(lead_id, data, cb.from_user),
                reply_markup=kb.admin_lead(lead_id),
            )
        except Exception:
            pass  # не роняем бота, если админ заблокировал его


@router.message(LeadForm.confirm)
async def confirm_wrong(msg: Message):
    await msg.answer(t.hint_confirm())
