"""Панель владельца: /admin — статистика; кнопки в уведомлениях — отметка «принята»."""
from aiogram import F, Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

import database
import keyboards as kb
import texts as t
from config import ADMIN_ID
from utils import safe_edit

router = Router()


def _is_admin(user_id: int) -> bool:
    return bool(ADMIN_ID) and user_id == ADMIN_ID


def _stats_text() -> str:
    cats = [(t.CATEGORIES.get(key, key), n) for key, n in database.category_stats()]
    return t.admin_stats(
        total=database.total_count(),
        today=database.today_count(),
        week=database.week_count(),
        cats=cats,
        recent=database.recent_leads(5),
    )


@router.message(Command("admin"))
async def cmd_admin(msg: Message, state: FSMContext):
    """Статистика заявок. Доступна только ADMIN_ID из .env."""
    if not _is_admin(msg.from_user.id):
        await msg.answer("⛔ Эта команда только для владельца бота.")
        return
    await state.clear()
    await msg.answer(_stats_text(), reply_markup=kb.admin_stats())


@router.callback_query(F.data == "adm:stats")
async def cb_stats(cb: CallbackQuery):
    if not _is_admin(cb.from_user.id):
        await cb.answer("⛔ Только для владельца", show_alert=True)
        return
    await safe_edit(cb.message, _stats_text(), kb.admin_stats())
    await cb.answer()


@router.callback_query(F.data.startswith("adm:done:"))
async def cb_done(cb: CallbackQuery):
    """«✅ Отметить принятой» в уведомлении о заявке."""
    if not _is_admin(cb.from_user.id):
        await cb.answer("⛔ Только для владельца", show_alert=True)
        return
    try:
        lead_id = int(cb.data.rsplit(":", 1)[1])
    except ValueError:
        await cb.answer()
        return
    database.set_status(lead_id, "done")
    row = database.get_lead(lead_id)
    if row:
        await safe_edit(cb.message, t.admin_done(row), None)
    await cb.answer("✅ Отмечено")
