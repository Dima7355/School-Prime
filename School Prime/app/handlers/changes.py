from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
import logging

from app.database.database import db
from app.services.giga_chat import giga_chat_service

router = Router()
logger = logging.getLogger(__name__)


class ChangeProcessing(StatesGroup):
    waiting_for_change = State()


@router.message(Command("changes"))
@router.message(F.text == "🔄 Замены")
async def changes_menu(message: types.Message):
    """Меню управления заменами"""
    keyboard = types.ReplyKeyboardMarkup(
        keyboard=[
            [types.KeyboardButton(text="📝 Сообщить о замене")],
            [types.KeyboardButton(text="👁️ Посмотреть изменения")],
            [types.KeyboardButton(text="🔙 Назад")]
        ],
        resize_keyboard=True
    )

    await message.answer(
        "🔄 Управление заменами уроков\n\n"
        "Вы можете:\n"
        "• 📝 Сообщить о замене (текстом или фото)\n"
        "• 👁️ Посмотреть активные изменения\n"
        "• ↩️ Отменить последнее изменение",
        reply_markup=keyboard
    )


@router.message(F.text == "📝 Сообщить о замене")
async def report_change(message: types.Message, state: FSMContext):
    """Начало процесса сообщения о замене"""
    await message.answer(
        "📝 Пришлите информацию о замене:\n\n"
        "• Текстом: 'Завтра математики не будет' или 'Химия переносится в 205 кабинет'\n"
        "• Фото: сфотографируйте объявление о заменах\n\n"
        "Или нажмите 🔙 Назад для отмены",
        reply_markup=types.ReplyKeyboardRemove()
    )
    await state.set_state(ChangeProcessing.waiting_for_change)


@router.message(ChangeProcessing.waiting_for_change)
async def process_change(message: types.Message, state: FSMContext):
    """Обрабатывает сообщение о замене"""
    if message.text == "🔙 Назад":
        await state.clear()
        await changes_menu(message)
        return

    try:
        # Обрабатываем текстовое сообщение
        if message.text:
            response = await giga_chat_service.process_change_message(message.text, message.from_user.id)
            await message.answer(response, parse_mode="HTML")

        # Обрабатываем фото (можно добавить OCR)
        elif message.photo:
            await message.answer("📸 Фото получено. Обрабатываю...")
            # Здесь будет интеграция с OCR
            await message.answer("🔧 OCR обработка фото временно недоступна. Пришлите текст описания замен.")

        await state.clear()

    except Exception as e:
        logger.error(f"Change processing error: {e}")
        await message.answer("❌ Ошибка обработки. Попробуйте еще раз.")
        await state.clear()


@router.message(F.text == "👁️ Посмотреть изменения")
async def show_changes(message: types.Message):
    """Показывает активные изменения"""
    async with db.async_session() as session:
        from app.database.models import TemporaryChange, Subject
        from sqlalchemy import select
        from datetime import datetime

        result = await session.execute(
            select(TemporaryChange, Subject)
            .join(Subject, TemporaryChange.new_subject_id == Subject.id)
            .where(
                TemporaryChange.user_id == message.from_user.id,
                TemporaryChange.is_applied == True,
                TemporaryChange.change_date >= datetime.now().date()
            )
        )
        changes = result.all()

        if not changes:
            await message.answer("✅ На ближайшие дни замен нет!")
            return

        changes_text = "🔄 <b>Активные изменения:</b>\n\n"
        for change, subject in changes:
            changes_text += f"📅 {change.change_date.strftime('%d.%m')}: {subject.name}\n"
            changes_text += f"📝 {change.reason or 'Без указания причины'}\n\n"

        await message.answer(changes_text, parse_mode="HTML")