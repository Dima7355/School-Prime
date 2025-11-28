
# from aiogram import Router, types, F
# from aiogram.filters import Command
# from aiogram.fsm.context import FSMContext
# import logging
# import re
#
# from app.services.giga_chat import giga_chat_service
# from app.keyboards.main_menu import get_main_menu
#
# router = Router()
# logger = logging.getLogger(__name__)
#
# # Хранилище контекста диалогов
# user_contexts = {}
#
#
# @router.message(Command("ask"))
# @router.message(F.text.startswith("?"))
# async def ask_gigachat(message: types.Message):
#     """Обработчик вопросов к AI с учетом расписания"""
#     user_id = message.from_user.id
#
#     # Извлекаем вопрос
#     if message.text.startswith('?'):
#         question = message.text[1:].strip()  # Убираем только первый ?
#     else:
#         question = message.text.replace('/ask', '').strip()
#
#     if not question:
#         await message.answer(
#             "❌ Пожалуйста, задайте вопрос после команды /ask или символа ?\n\n"
#             "Примеры:\n"
#             "• <code>/ask Как решить квадратное уравнение?</code>\n"
#             "• <code>?Что такое фотосинтез</code>",
#             parse_mode="HTML"
#         )
#         return
#
#     # Проверяем, относится ли вопрос к учебе
#     if not giga_chat_service.is_educational_question(question):
#         await message.answer(
#             "❓ Извините, я не могу ответить на этот вопрос.\n\n"
#             "🎓 <b>Я создан для помощи с учебными делами:</b>\n"
#             "• 📅 Расписание уроков\n"
#             "• 🏫 Информация о кабинетах\n"
#             "• 📚 Домашние задания\n"
#             "• 🗓️ Школьные события\n"
#             "• 💬 Учебные вопросы\n\n"
#             "📚 <b>Примеры учебных вопросов:</b>\n"
#             "• «Как решить уравнение?»\n"
#             "• «Что такое фотосинтез?»\n"
#             "• «Объясни правило по русскому языку»\n"
#             "• «Помоги с домашним заданием по физике»",
#             parse_mode="HTML"
#         )
#         return
#
#     # Отправляем сообщение о обработке
#     processing_msg = await message.answer("🤔 Думаю над ответом...")
#
#     try:
#         # Получаем историю диалога
#         if user_id not in user_contexts:
#             user_contexts[user_id] = []
#
#         # 🔧 Передаем user_id для работы с расписанием
#         response = await giga_chat_service.get_response(
#             question,
#             user_id=user_id,
#             context=user_contexts[user_id]
#         )
#
#         # Обновляем контекст
#         user_contexts[user_id].append(question)
#         if len(user_contexts[user_id]) > 10:
#             user_contexts[user_id] = user_contexts[user_id][-10:]
#
#         await processing_msg.delete()
#
#         # Отправляем ответ с красивым форматированием
#         await message.answer(
#             f"💡 <b>GigaChat Assistant:</b>\n\n{response}",
#             parse_mode="HTML"
#         )
#
#     except Exception as e:
#         logger.error(f"GigaChat error: {e}")
#         await processing_msg.delete()
#         await message.answer(
#             "❌ Произошла ошибка при обращении к AI-помощнику.\n\n"
#             "🔧 <b>Что можно сделать:</b>\n"
#             "• Попробуйте переформулировать вопрос\n"
#             "• Убедитесь, что вопрос учебный\n"
#             "• Попробуйте позже\n"
#             "• Используйте другие функции бота",
#             parse_mode="HTML"
#         )
#
#
# @router.message(Command("ai"))
# async def ai_help(message: types.Message):
#     """Помощь по использованию AI"""
#     help_text = (
#         "🤖 <b>AI-помощник GigaChat</b>\n\n"
#         "🎯 <b>Для учебных вопросов:</b>\n"
#         "• Математика, физика, химия\n"
#         "• Русский язык и литература\n"
#         "• История, география, биология\n"
#         "• Иностранные языки\n"
#         "• Подготовка к экзаменам\n\n"
#         "📝 <b>Как использовать:</b>\n"
#         "<code>/ask Ваш вопрос</code>\n"
#         "<code>?Ваш вопрос</code>\n\n"
#         "🔄 <b>Другие команды:</b>\n"
#         "/my_schedule - Ваше расписание\n"
#         "/clear_context - Очистить историю\n"
#         "/ai - Эта справка\n\n"
#         "💡 <b>Совет:</b> Задавайте конкретные вопросы для лучших ответов!"
#     )
#     await message.answer(help_text, parse_mode="HTML")
#
#
# @router.message(Command("my_schedule"))
# async def show_my_schedule(message: types.Message):
#     """Показывает расписание пользователя через AI"""
#     user_id = message.from_user.id
#
#     processing_msg = await message.answer("📅 Загружаю ваше расписание...")
#
#     try:
#         # Используем GigaChat для форматирования расписания
#         response = await giga_chat_service.get_response(
#             "Покажи мое расписание",
#             user_id=user_id
#         )
#
#         await processing_msg.delete()
#
#         if "нет расписания" in response.lower():
#             await message.answer(
#                 f"📅 <b>Ваше расписание:</b>\n\n{response}\n\n"
#                 "💡 <b>Совет:</b> Добавьте уроки через меню '📅 Настроить расписание'",
#                 parse_mode="HTML"
#             )
#         else:
#             await message.answer(
#                 f"📅 <b>Ваше расписание:</b>\n\n{response}",
#                 parse_mode="HTML"
#             )
#
#     except Exception as e:
#         logger.error(f"Schedule error: {e}")
#         await processing_msg.delete()
#         await message.answer(
#             "❌ Не удалось загрузить расписание.\n\n"
#             "💡 <b>Попробуйте:</b>\n"
#             "• Добавить расписание через меню\n"
#             "• Проверить настройки профиля\n"
#             "• Использовать команду /schedule",
#             parse_mode="HTML"
#         )
#
#
# @router.message(Command("clear_context"))
# async def clear_context(message: types.Message):
#     """Очищает контекст диалога"""
#     user_id = message.from_user.id
#     if user_id in user_contexts:
#         user_contexts[user_id] = []
#         await message.answer(
#             "✅ <b>Контекст диалога очищен!</b>\n\n"
#             "Теперь AI не будет помнить предыдущие сообщения.",
#             parse_mode="HTML"
#         )
#     else:
#         await message.answer("🤷 Контекст уже пуст.")
#
#
# @router.message(F.text)
# async def handle_educational_questions(message: types.Message):
#     """Автоматически определяет учебные вопросы"""
#     # Пропускаем команды
#     if message.text.startswith('/'):
#         return
#
#     # 🔧 РАСШИРЕННЫЙ СПИСОК КНОПОК ДЛЯ ПРОПУСКА
#     menu_buttons = [
#         "📅 Настроить расписание", "👁️ Посмотреть расписание", "🕒 Сегодня",
#         "🤖 AI-помощник", "📚 Домашние задания", "🏫 Кабинеты", "🗓️ События",
#         "⚙️ Настройки", "🔙 Назад", "🔙 Отмена", "Ввести вручную",
#         "1", "2", "3", "4", "5", "6", "7", "8",
#         "Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота",
#         "08:30-09:15", "09:25-10:10", "10:20-11:05", "11:15-12:00",
#         "12:10-12:55", "13:05-13:50", "14:00-14:45", "14:55-15:40"
#     ]
#     if message.text in menu_buttons:
#         return
#
#     # 🔧 ПРОВЕРЯЕМ ЧТО ЭТО НЕ ОТВЕТ ИЗ ПРОЦЕССА НАСТРОЙКИ РАСПИСАНИЯ
#     if any(word in message.text.lower() for word in
#            ['математика', 'физика', 'химия', 'русский', 'литература', 'история', 'география', 'биология', 'английский',
#             'информатика']):
#         # Если это короткий ответ с названием предмета - пропускаем
#         if len(message.text.strip()) < 20:
#             return
#
#     # 🔧 ПРОВЕРЯЕМ ЧТО ЭТО НЕ НОМЕР КАБИНЕТА
#     if re.match(r'^\d+$', message.text.strip()):  # Если сообщение состоит только из цифр
#         return
#
#     question_indicators = ['?', 'как', 'что', 'почему', 'зачем', 'объясни', 'помоги', 'подскажи']
#     text_lower = message.text.lower()
#
#     # 🔧 УБРАЛИ ПРОВЕРКУ НА ДЛИНУ 15 СИМВОЛОВ, ОСТАВИЛИ ТОЛЬКО ЗНАК ВОПРОСА
#     if ('?' in message.text and
#             any(indicator in text_lower for indicator in question_indicators) and
#             giga_chat_service.is_educational_question(message.text)):
#         # Создаем инлайн-кнопку для быстрого перехода
#         keyboard = types.InlineKeyboardMarkup(
#             inline_keyboard=[
#                 [
#                     types.InlineKeyboardButton(
#                         text="🤖 Задать вопрос AI",
#                         callback_data="ask_ai_help"
#                     )
#                 ]
#             ]
#         )
#
#         await message.answer(
#             "🤖 <b>Вижу, что у вас учебный вопрос!</b>\n\n"
#             "Для подробных ответов используйте AI-помощник:\n\n"
#             "📝 <b>Быстрые команды:</b>\n"
#             "<code>/ask Ваш вопрос</code>\n"
#             "<code>?Ваш вопрос</code>\n\n"
#             "🎯 <b>AI поможет с:</b>\n"
#             "• Объяснением сложных тем\n"
#             "• Решением задач\n"
#             "• Подготовкой к экзаменам\n"
#             "• Домашними заданиями",
#             parse_mode="HTML",
#             reply_markup=keyboard
#         )
#
#
# @router.callback_query(F.data == "ask_ai_help")
# async def ask_ai_callback(callback: types.CallbackQuery):
#     """Обработчик кнопки AI-помощника"""
#     await callback.message.edit_text(
#         "🤖 <b>Задайте вопрос AI-помощнику:</b>\n\n"
#         "Просто напишите:\n"
#         "<code>/ask Ваш вопрос</code>\n\n"
#         "Или начните сообщение с <code>?</code>\n"
#         "<code>?Ваш вопрос</code>",
#         parse_mode="HTML"
#     )
#     await callback.answer()
from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
import logging

from app.services.giga_chat import giga_chat_service
from app.keyboards.main_menu import get_main_menu

router = Router()
logger = logging.getLogger(__name__)

# 🔧 УПРОЩАЕМ: Только контекст диалога для AI (последние 5 сообщений)
user_contexts = {}


@router.message(Command("ask"))
@router.message(F.text.startswith("?"))
async def ask_gigachat(message: types.Message):
    """Обработчик вопросов к AI"""
    user_id = message.from_user.id

    # Извлекаем вопрос
    if message.text.startswith('?'):
        question = message.text[1:].strip()
    else:
        question = message.text.replace('/ask', '').strip()

    if not question:
        await message.answer(
            "❌ Пожалуйста, задайте вопрос после команды /ask или символа ?",
            parse_mode="HTML"
        )
        return

    # Проверяем, относится ли вопрос к учебе
    if not giga_chat_service.is_educational_question(question):
        await message.answer(
            "❓ Извините, я могу отвечать только на учебные вопросы.",
            parse_mode="HTML"
        )
        return

    processing_msg = await message.answer("🤔 Думаю над ответом...")

    try:
        # 🔧 УПРОЩАЕМ: Инициализируем контекст если нужно
        if user_id not in user_contexts:
            user_contexts[user_id] = []

        # Получаем ответ от AI
        response = await giga_chat_service.get_response(
            question,
            user_id=user_id,
            context=user_contexts[user_id]
        )

        # 🔧 УПРОЩАЕМ: Сохраняем только последние 3 сообщения для контекста
        user_contexts[user_id].append(question)
        if len(user_contexts[user_id]) > 3:
            user_contexts[user_id] = user_contexts[user_id][-3:]

        await processing_msg.delete()
        await message.answer(
            f"💡 <b>GigaChat Assistant:</b>\n\n{response}",
            parse_mode="HTML"
        )

    except Exception as e:
        logger.error(f"GigaChat error: {e}")
        await processing_msg.delete()
        await message.answer("❌ Ошибка при обращении к AI-помощнику.")


@router.message(Command("ai"))
async def ai_help(message: types.Message):
    """Помощь по использованию AI"""
    help_text = (
        "🤖 <b>AI-помощник GigaChat</b>\n\n"
        "🎯 <b>Для учебных вопросов:</b>\n"
        "/ask Ваш вопрос\n"
        "?Ваш вопрос\n\n"
        "🔄 Очистить историю: /clear_context"
    )
    await message.answer(help_text, parse_mode="HTML")


@router.message(Command("clear_context"))
async def clear_context(message: types.Message):
    """Очищает контекст диалога"""
    user_id = message.from_user.id
    if user_id in user_contexts:
        user_contexts[user_id] = []
        await message.answer("✅ Контекст диалога очищен!")
    else:
        await message.answer("🤷 Контекст уже пуст.")


@router.message(F.text)
async def handle_educational_questions(message: types.Message):
    """Автоматически определяет учебные вопросы"""
    # 🔧 УПРОЩАЕМ: Только базовые проверки

    # Пропускаем команды
    if message.text.startswith('/'):
        return

    # Пропускаем кнопки меню
    menu_buttons = [
        "📅 Настроить расписание", "👁️ Посмотреть расписание", "🕒 Сегодня",
        "🤖 AI-помощник", "📚 Домашние задания", "🏫 Кабинеты", "🗓️ События",
        "⚙️ Настройки", "🔙 Назад", "🔙 Отмена", "Ввести вручную"
    ]
    if message.text in menu_buttons:
        return

    # 🔧 УПРОЩАЕМ: Только явные вопросы со знаком ?
    if '?' in message.text and giga_chat_service.is_educational_question(message.text):
        await message.answer(
            "🤖 Вижу учебный вопрос! Используйте:\n"
            "/ask Ваш вопрос\n"
            "?Ваш вопрос",
            parse_mode="HTML"
        )


@router.callback_query(F.data == "ask_ai_help")
async def ask_ai_callback(callback: types.CallbackQuery):
    """Обработчик кнопки AI-помощника"""
    await callback.message.edit_text(
        "🤖 Используйте:\n/ask Ваш вопрос\n?Ваш вопрос",
        parse_mode="HTML"
    )
    await callback.answer()


@router.message(F.text)
async def handle_giga_chat_message(message: types.Message):
    """Обработка текстовых сообщений для GigaChat"""
    user_id = message.from_user.id

    # Показываем индикатор набора
    await message.bot.send_chat_action(chat_id=message.chat.id, action="typing")

    # Получаем ответ от GigaChat
    response = await giga_chat_service.get_response(
        user_message=message.text,
        user_id=user_id
    )

    await message.answer(response, parse_mode="HTML")