"""Главное меню и информационные разделы: «Как это работает», «Стоимость», «Контакты»."""
from aiogram import F, Router
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message, ReplyKeyboardRemove

import keyboards as kb
import texts as t
from utils import safe_edit

router = Router()


# ─────────────────── Команды ───────────────────

@router.message(CommandStart())
async def cmd_start(msg: Message, state: FSMContext):
    """Любой вход: сброс состояния + приветствие с меню."""
    await state.clear()
    await msg.answer(t.welcome(), reply_markup=kb.main_menu())


@router.message(Command("help"))
async def cmd_help(msg: Message):
    await msg.answer(t.help_text())


@router.message(Command("cancel"))
async def cmd_cancel(msg: Message, state: FSMContext):
    """Отмена формы: сбрасываем состояние и убираем клавиатуру с номером."""
    if await state.get_state() is None:
        await msg.answer("Нечего отменять 🙂 Нажмите /start — главное меню.")
        return
    await state.clear()
    await msg.answer("❌ Заявка отменена.", reply_markup=ReplyKeyboardRemove())
    await msg.answer(t.welcome(), reply_markup=kb.main_menu())


# ─────────────────── Навигация по меню ───────────────────

@router.callback_query(F.data == "menu:main")
async def menu_main(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await safe_edit(cb.message, t.welcome(), kb.main_menu())
    await cb.answer()


@router.callback_query(F.data == "menu:how")
async def menu_how(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await safe_edit(cb.message, t.how(), kb.home())
    await cb.answer()


@router.callback_query(F.data == "menu:price")
async def menu_price(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await safe_edit(cb.message, t.price(), kb.home())
    await cb.answer()


@router.callback_query(F.data == "menu:contact")
async def menu_contact(cb: CallbackQuery, state: FSMContext):
    await state.clear()
    await safe_edit(cb.message, t.contact(), kb.contact_block())
    await cb.answer()
