from aiogram import Router, types, F
from aiogram.filters import Command
import logging

from app.services.giga_chat import giga_chat_service

router = Router()
logger = logging.getLogger(__name__)


@router.message(Command("workload"))
@router.message(F.text == "⚖️ Нагрузка")
async def analyze_workload(message: types.Message):
    """Анализирует учебную нагрузку"""
    processing_msg = await message.answer("📊 Анализирую вашу нагрузку...")

    try:
        response = await giga_chat_service.analyze_workload(message.from_user.id)
        await processing_msg.delete()
        await message.answer(response, parse_mode="HTML")

    except Exception as e:
        logger.error(f"Workload analysis error: {e}")
        await processing_msg.delete()
        await message.answer("❌ Не удалось проанализировать нагрузку. Попробуйте позже.")


@router.message(F.text == "📚 Домашние задания")
async def homework_management(message: types.Message):
    """Управление домашними заданиями"""
    keyboard = types.ReplyKeyboardMarkup(
        keyboard=[
            [types.KeyboardButton(text="➕ Добавить ДЗ"), types.KeyboardButton(text="📋 Список ДЗ")],
            [types.KeyboardButton(text="✅ Отметить выполненным"), types.KeyboardButton(text="🔙 Назад")]
        ],
        resize_keyboard=True
    )

    await message.answer(
        "📚 Управление домашними заданиями\n\n"
        "Добавляйте задания, отслеживайте прогресс и получайте рекомендации по тайм-менеджменту!",
        reply_markup=keyboard
    )