import logging
from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from datetime import datetime
from sqlalchemy import select, and_, or_

from app.database.database import db
from app.database.models import Schedule, User
from app.keyboards.main_menu import get_schedule_keyboard, get_main_menu

router = Router()
logger = logging.getLogger(__name__)

class ScheduleSetup(StatesGroup):
    waiting_for_day = State()
    waiting_for_lesson_number = State()
    waiting_for_subject = State()
    waiting_for_classroom = State()
    waiting_for_time = State()


@router.message(F.text == "📅 Расписание")
@router.message(Command("schedule"))
async def schedule_menu(message: types.Message):
    """Меню расписания"""
    await message.answer(
        "📅 Управление расписанием\n\n"
        "Вы можете:\n"
        "• 📝 Добавить уроки\n"
        "• 👁️ Посмотреть расписание\n"
        "• ✏️ Изменить расписание\n"
        "• 🕒 Добавить временные изменения\n"
        "• 🗑️ Удалить уроки",
        reply_markup=get_schedule_keyboard(),
        parse_mode="Markdown"
    )


@router.message(F.text == "📝 Добавить уроки")
async def start_schedule_setup(message: types.Message, state: FSMContext):
    """Начало настройки расписания"""
    days_keyboard = types.ReplyKeyboardMarkup(
        keyboard=[
            [types.KeyboardButton(text="Понедельник"), types.KeyboardButton(text="Вторник")],
            [types.KeyboardButton(text="Среда"), types.KeyboardButton(text="Четверг")],
            [types.KeyboardButton(text="Пятница"), types.KeyboardButton(text="Суббота")],
            [types.KeyboardButton(text="🔙 Отмена")]
        ],
        resize_keyboard=True
    )

    await message.answer(
        "Выберите день недели для добавления урока:",
        reply_markup=days_keyboard,
        parse_mode="Markdown"
    )
    await state.set_state(ScheduleSetup.waiting_for_day)


@router.message(ScheduleSetup.waiting_for_day)
async def process_day(message: types.Message, state: FSMContext):
    """Обрабатываем выбранный день"""
    if message.text == "🔙 Отмена":
        await state.clear()
        await schedule_menu(message)
        return

    await state.update_data(day=message.text)

    lesson_keyboard = types.ReplyKeyboardMarkup(
        keyboard=[
            [types.KeyboardButton(text="1"), types.KeyboardButton(text="2"), types.KeyboardButton(text="3")],
            [types.KeyboardButton(text="4"), types.KeyboardButton(text="5"), types.KeyboardButton(text="6")],
            [types.KeyboardButton(text="7"), types.KeyboardButton(text="8"), types.KeyboardButton(text="🔙 Назад")]
        ],
        resize_keyboard=True
    )

    await message.answer(
        "Выберите номер урока:",
        reply_markup=lesson_keyboard,
        parse_mode="Markdown"
    )
    await state.set_state(ScheduleSetup.waiting_for_lesson_number)


@router.message(ScheduleSetup.waiting_for_lesson_number)
async def process_lesson_number(message: types.Message, state: FSMContext):
    """Обрабатываем номер урока"""
    if message.text == "🔙 Назад":
        await start_schedule_setup(message, state)
        return

    try:
        lesson_number = int(message.text)
        await state.update_data(lesson_number=lesson_number)

        await message.answer(
            "Введите название предмета:",
            reply_markup=types.ReplyKeyboardRemove(),
            parse_mode="Markdown"
        )
        await state.set_state(ScheduleSetup.waiting_for_subject)
    except ValueError:
        await message.answer("Пожалуйста, введите число от 1 до 8")


@router.message(ScheduleSetup.waiting_for_subject)
async def process_subject(message: types.Message, state: FSMContext):
    """Обрабатываем предмет"""
    await state.update_data(subject=message.text)

    await message.answer("Введите номер кабинета:")
    await state.set_state(ScheduleSetup.waiting_for_classroom)


@router.message(ScheduleSetup.waiting_for_classroom)
async def process_classroom(message: types.Message, state: FSMContext):
    """Обрабатываем кабинет"""
    await state.update_data(classroom=message.text)

    time_keyboard = types.ReplyKeyboardMarkup(
        keyboard=[
            [types.KeyboardButton(text="08:30-09:10"), types.KeyboardButton(text="09:25-10:05")],
            [types.KeyboardButton(text="10:20-11:00"), types.KeyboardButton(text="11:15-12:55")],
            [types.KeyboardButton(text="12:10-12:50"), types.KeyboardButton(text="13:05-13:45")],
            [types.KeyboardButton(text="14:00-14:40"), types.KeyboardButton(text="14:55-15:35")],
            [types.KeyboardButton(text="🔙 Назад")]
        ],
        resize_keyboard=True
    )

    await message.answer(
        "Выберите или введите время урока (формат: ЧЧ:ММ-ЧЧ:ММ):",
        reply_markup=time_keyboard
    )
    await state.set_state(ScheduleSetup.waiting_for_time)


@router.message(ScheduleSetup.waiting_for_time)
async def process_time(message: types.Message, state: FSMContext):
    """Обработка времени и сохранение урока с проверкой пересечений"""
    logger.info(f"🔍 Начало обработки времени: {message.text}")

    if message.text == "🔙 Назад":
        await process_classroom(message, state)
        return

    try:
        time_text = message.text.strip()
        logger.info(f"🔍 Обрабатываем время: {time_text}")

        # Получаем данные из состояния
        data = await state.get_data()
        logger.info(f"🔍 Данные из состояния: {data}")

        if not data:
            await message.answer("❌ Данные потеряны. Начните заново: /schedule")
            await state.clear()
            return

        # НОРМАЛИЗАЦИЯ ВРЕМЕНИ
        def normalize_time(time_str):
            """Приводит время к формату ЧЧ:ММ"""
            time_str = time_str.replace('.', ':')

            if ':' not in time_str:
                if len(time_str) == 3:  # 830
                    hours = time_str[0]
                    minutes = time_str[1:3]
                elif len(time_str) == 4:  # 0830
                    hours = time_str[0:2]
                    minutes = time_str[2:4]
                else:
                    return None
            else:
                parts = time_str.split(':')
                if len(parts) != 2:
                    return None
                hours, minutes = parts

            try:
                h = int(hours)
                m = int(minutes)
                if 0 <= h <= 23 and 0 <= m <= 59:
                    return f"{h:02d}:{m:02d}"
            except ValueError:
                pass
            return None

        # Разделяем время
        if '-' not in time_text:
            await message.answer(
                "❌ *Неверный формат! Используй ЧЧ:ММ-ЧЧ:ММ*",
                parse_mode="Markdown"
            )
            return

        start_time, end_time = time_text.split('-')
        normalized_start = normalize_time(start_time.strip())
        normalized_end = normalize_time(end_time.strip())

        if not normalized_start or not normalized_end:
            await message.answer(
                "❌ *Неверный формат времени!*\n\n"
                "Примеры правильных форматов:\n"
                "• 08:30-09:15\n• 8:30-9:15\n• 830-915",
                parse_mode="Markdown"
            )
            return

        logger.info(f"🔍 Нормализованное время: {normalized_start}-{normalized_end}")

        # СОХРАНЕНИЕ В БАЗУ ДАННЫХ С ПРОВЕРКАМИ
        async with db.async_session() as session:
            try:
                # Получаем пользователя
                user_result = await session.execute(
                    select(User).where(User.telegram_id == message.from_user.id)
                )
                user = user_result.scalar_one_or_none()

                if not user:
                    await message.answer("❌ Пользователь не найден.")
                    await state.clear()
                    return

                user_id = user.id

                # Преобразуем день на английский
                day_en = {
                    "Понедельник": "monday", "Вторник": "tuesday", "Среда": "wednesday",
                    "Четверг": "thursday", "Пятница": "friday", "Суббота": "saturday"
                }.get(data['day'], data['day'].lower())

                # ПРОВЕРКА 1: Урок с таким же номером в этот день
                same_number_lesson = await session.execute(
                    select(Schedule).where(
                        Schedule.user_id == user_id,
                        Schedule.day_of_week == day_en,
                        Schedule.lesson_number == data['lesson_number']
                    )
                )
                same_number_lesson = same_number_lesson.scalar_one_or_none()

                # ПРОВЕРКА 2: Пересечение времени с другими уроками
                time_conflict_lessons = await session.execute(
                    select(Schedule).where(
                        Schedule.user_id == user_id,
                        Schedule.day_of_week == day_en,
                        Schedule.lesson_number != data['lesson_number'],
                        or_(
                            and_(
                                Schedule.start_time <= normalized_start,
                                Schedule.end_time > normalized_start
                            ),
                            and_(
                                Schedule.start_time < normalized_end,
                                Schedule.end_time >= normalized_end
                            ),
                            and_(
                                Schedule.start_time >= normalized_start,
                                Schedule.end_time <= normalized_end
                            ),
                            and_(
                                Schedule.start_time <= normalized_start,
                                Schedule.end_time >= normalized_end
                            )
                        )
                    )
                )
                time_conflict_lessons = time_conflict_lessons.scalars().all()

                # ОБРАБОТКА РЕЗУЛЬТАТОВ ПРОВЕРОК
                if time_conflict_lessons:
                    conflict_info = "\n".join([
                        f"• Урок {conflict.lesson_number}: {conflict.subject} ({conflict.start_time}-{conflict.end_time})"
                        for conflict in time_conflict_lessons
                    ])

                    await message.answer(
                        f"❌ *Время пересекается с другими уроками!*\n\n"
                        f"Выбранное время: *{normalized_start}-{normalized_end}*\n\n"
                        f"*Конфликтующие уроки:*\n{conflict_info}\n\n"
                        f"💡 *Выберите другое время или измените номер урока*",
                        parse_mode="Markdown",
                        reply_markup=types.ReplyKeyboardRemove()
                    )
                    return

                # СОХРАНЕНИЕ УРОКА
                if same_number_lesson:
                    same_number_lesson.subject = data['subject']
                    same_number_lesson.classroom = data['classroom']
                    same_number_lesson.start_time = normalized_start
                    same_number_lesson.end_time = normalized_end
                    action = "обновлен"
                else:
                    schedule = Schedule(
                        user_id=user_id,
                        day_of_week=day_en,
                        lesson_number=data['lesson_number'],
                        subject=data['subject'],
                        classroom=data['classroom'],
                        start_time=normalized_start,
                        end_time=normalized_end,
                        is_permanent=True,
                        created_at=datetime.utcnow()
                    )
                    session.add(schedule)
                    action = "добавлен"

                await session.commit()

                # СООБЩЕНИЕ ОБ УСПЕХЕ
                time_format_info = ""
                if time_text != f"{normalized_start}-{normalized_end}":
                    time_format_info = f"\n💡 *Примечание:* Время преобразовано в '{normalized_start}-{normalized_end}'"

                success_message = (
                    f"✅ *Урок {action}!*\n\n"
                    f"📅 *День:* {data['day']}\n"
                    f"🔢 *Урок:* {data['lesson_number']}\n"
                    f"📚 *Предмет:* {data['subject']}\n"
                    f"🏫 *Кабинет:* {data['classroom']}\n"
                    f"🕐 *Время:* {normalized_start}-{normalized_end}"
                    f"{time_format_info}"
                )

                if same_number_lesson:
                    success_message += f"\n\n🔁 *Существующий урок с номером {data['lesson_number']} был заменен*"

                await message.answer(
                    success_message,
                    parse_mode="Markdown",
                    reply_markup=types.ReplyKeyboardRemove()
                )

            except Exception as e:
                logger.error(f"❌ Ошибка при сохранении в БД: {e}")
                await message.answer(
                    "❌ Ошибка при сохранении урока. Попробуйте еще раз.\n\n"
                    "Начните заново: /schedule"
                )
                await session.rollback()

    except Exception as e:
        logger.error(f"❌ Общая ошибка в process_time: {e}")
        await message.answer(
            "❌ Произошла ошибка. Попробуйте еще раз.\n\n"
            "Начните заново: /schedule"
        )

    finally:
        await state.clear()
# import logging
# from aiogram import Router, types, F
# from aiogram.filters import Command
# from aiogram.fsm.context import FSMContext
# from aiogram.fsm.state import State, StatesGroup
# from datetime import datetime, timedelta
# from sqlalchemy import select
#
# from app.database.database import db
# from app.database.models import Schedule, TemporaryChange, User
# from app.keyboards.main_menu import get_schedule_keyboard, get_main_menu
# from app.database.helpers import get_user_by_telegram_id
# from app.utils.formatter import formatter
# from app.database.database import db
# from app.database.models import Schedule
#
# router = Router()
# logger = logging.getLogger(__name__)
#
# class ScheduleSetup(StatesGroup):
#     waiting_for_day = State()
#     waiting_for_lesson_number = State()
#     waiting_for_subject = State()
#     waiting_for_classroom = State()
#     waiting_for_time = State()
#
#
# @router.message(F.text == "📅 Настроить расписание")
# @router.message(Command("schedule"))
# async def schedule_menu(message: types.Message):
#     """Меню расписания"""
#     await message.answer(
#         "📅 Управление расписанием\n\n"
#         "Вы можете:\n"
#         "• 📝 Добавить уроки\n"
#         "• 👁️ Посмотреть расписание\n"
#         "• ✏️ Изменить расписание\n"
#         "• 🕒 Добавить временные изменения\n"
#         "• 🗑️ Удалить уроки",
#         reply_markup=get_schedule_keyboard(),
#         parse_mode="Markdown"
#     )
#
#
# @router.message(F.text == "📝 Добавить уроки")
# async def start_schedule_setup(message: types.Message, state: FSMContext):
#     """Начало настройки расписания"""
#     days_keyboard = types.ReplyKeyboardMarkup(
#         keyboard=[
#             [types.KeyboardButton(text="Понедельник"), types.KeyboardButton(text="Вторник")],
#             [types.KeyboardButton(text="Среда"), types.KeyboardButton(text="Четверг")],
#             [types.KeyboardButton(text="Пятница"), types.KeyboardButton(text="Суббота")],
#             [types.KeyboardButton(text="🔙 Отмена")]
#         ],
#         resize_keyboard=True
#     )
#
#     await message.answer(
#         "Выберите день недели для добавления урока:",
#         reply_markup=days_keyboard,
#         parse_mode="Markdown"
#     )
#     await state.set_state(ScheduleSetup.waiting_for_day)
#
#
# @router.message(ScheduleSetup.waiting_for_day)
# async def process_day(message: types.Message, state: FSMContext):
#     """Обрабатываем выбранный день"""
#     if message.text == "🔙 Отмена":
#         await state.clear()
#         await schedule_menu(message)
#         return
#
#     await state.update_data(day=message.text)
#
#     lesson_keyboard = types.ReplyKeyboardMarkup(
#         keyboard=[
#             [types.KeyboardButton(text="1"), types.KeyboardButton(text="2"), types.KeyboardButton(text="3")],
#             [types.KeyboardButton(text="4"), types.KeyboardButton(text="5"), types.KeyboardButton(text="6")],
#             [types.KeyboardButton(text="7"), types.KeyboardButton(text="8"), types.KeyboardButton(text="🔙 Назад")]
#         ],
#         resize_keyboard=True
#     )
#
#     await message.answer(
#         "Выберите номер урока:",
#         reply_markup=lesson_keyboard,
#         parse_mode = "Markdown"
#     )
#     await state.set_state(ScheduleSetup.waiting_for_lesson_number)
#
#
# @router.message(ScheduleSetup.waiting_for_lesson_number)
# async def process_lesson_number(message: types.Message, state: FSMContext):
#     """Обрабатываем номер урока"""
#     if message.text == "🔙 Назад":
#         await start_schedule_setup(message, state)
#         return
#
#     try:
#         lesson_number = int(message.text)
#         await state.update_data(lesson_number=lesson_number)
#
#         await message.answer(
#             "Введите название предмета:",
#             reply_markup=types.ReplyKeyboardRemove(),
#             parse_mode = "Markdown"
#         )
#         await state.set_state(ScheduleSetup.waiting_for_subject)
#     except ValueError:
#         await message.answer("Пожалуйста, введите число от 1 до 8")
#
#
# @router.message(ScheduleSetup.waiting_for_subject)
# async def process_subject(message: types.Message, state: FSMContext):
#     """Обрабатываем предмет"""
#     await state.update_data(subject=message.text)
#
#     await message.answer("Введите номер кабинета:")
#     await state.set_state(ScheduleSetup.waiting_for_classroom)
#
#
# @router.message(ScheduleSetup.waiting_for_classroom)
# async def process_classroom(message: types.Message, state: FSMContext):
#     """Обрабатываем кабинет"""
#     await state.update_data(classroom=message.text)
#
#     time_keyboard = types.ReplyKeyboardMarkup(
#         keyboard=[
#             [types.KeyboardButton(text="08:30-09:10"), types.KeyboardButton(text="09:25-10:05")],
#             [types.KeyboardButton(text="10:20-11:00"), types.KeyboardButton(text="11:15-12:55")],
#             [types.KeyboardButton(text="12:10-12:50"), types.KeyboardButton(text="13:05-13:45")],
#             [types.KeyboardButton(text="14:00-14:40"), types.KeyboardButton(text="14:55-15:35")],
#             [types.KeyboardButton(text="🔙 Назад")]
#         ],
#         resize_keyboard=True
#     )
#
#     await message.answer(
#         "Выберите или введите время урока (формат: ЧЧ:ММ-ЧЧ:ММ):",
#         reply_markup=time_keyboard
#     )
#     await state.set_state(ScheduleSetup.waiting_for_time)
#
#
# @router.message(ScheduleSetup.waiting_for_time)
# async def process_time(message: types.Message, state: FSMContext):
#     """Обработка времени и сохранение урока с проверкой пересечений"""
#     logger.info(f"🔍 Начало обработки времени: {message.text}")
#
#     if message.text == "🔙 Назад":
#         await process_classroom(message, state)
#         return
#
#     if message.text == "✏️ Другой формат":
#         await message.answer(
#             "✏️ Введи время в формате *ЧЧ:ММ-ЧЧ:ММ*\n\n"
#             "*Любой из этих форматов подойдет:*\n"
#             "• 08:30-09:15 ✅\n"
#             "• 8:30-9:15 ✅\n"
#             "• 8.30-9.15 ✅\n"
#             "• 830-915 ✅\n\n"
#             "*💡 Все форматы означают одинаковое время!*\n"
#             "Система автоматически преобразует их в единый формат.",
#             parse_mode="Markdown",
#             reply_markup=types.ReplyKeyboardRemove()
#         )
#         return
#
#     try:
#         time_text = message.text.strip()
#         logger.info(f"🔍 Обрабатываем время: {time_text}")
#
#         # Получаем данные из состояния
#         data = await state.get_data()
#         logger.info(f"🔍 Данные из состояния: {data}")
#
#         if not data:
#             await message.answer("❌ Данные потеряны. Начните заново: /schedule")
#             await state.clear()
#             return
#
#         # 🔧 НОРМАЛИЗАЦИЯ ВРЕМЕНИ
#         def normalize_time(time_str):
#             """Приводит время к формату ЧЧ:ММ"""
#             # Заменяем точки на двоеточия
#             time_str = time_str.replace('.', ':')
#
#             # Если нет двоеточий, пробуем разобрать компактный формат
#             if ':' not in time_str:
#                 if len(time_str) == 3:  # 830
#                     hours = time_str[0]
#                     minutes = time_str[1:3]
#                 elif len(time_str) == 4:  # 0830
#                     hours = time_str[0:2]
#                     minutes = time_str[2:4]
#                 else:
#                     return None
#             else:
#                 parts = time_str.split(':')
#                 if len(parts) != 2:
#                     return None
#                 hours, minutes = parts
#
#             try:
#                 h = int(hours)
#                 m = int(minutes)
#                 if 0 <= h <= 23 and 0 <= m <= 59:
#                     return f"{h:02d}:{m:02d}"
#             except ValueError:
#                 pass
#             return None
#
#         # Разделяем время
#         if '-' not in time_text:
#             await message.answer(
#                 "❌ *Неверный формат! Используй ЧЧ:ММ-ЧЧ:ММ*",
#                 parse_mode="Markdown"
#             )
#             return
#
#         start_time, end_time = time_text.split('-')
#         normalized_start = normalize_time(start_time.strip())
#         normalized_end = normalize_time(end_time.strip())
#
#         if not normalized_start or not normalized_end:
#             await message.answer(
#                 "❌ *Неверный формат времени!*\n\n"
#                 "Примеры правильных форматов:\n"
#                 "• 08:30-09:15\n• 8:30-9:15\n• 830-915",
#                 parse_mode="Markdown"
#             )
#             return
#
#         logger.info(f"🔍 Нормализованное время: {normalized_start}-{normalized_end}")
#
#         # 🔧 СОХРАНЕНИЕ В БАЗУ ДАННЫХ С ПРОВЕРКАМИ
#         async with db.async_session() as session:
#             try:
#                 # 🔧 ИСПОЛЬЗУЕМ user_id НАПРЯМУЮ ИЗ TELEGRAM
#                 user_id = message.from_user.id
#
#                 # Преобразуем день на английский
#                 day_en = {
#                     "Понедельник": "monday", "Вторник": "tuesday", "Среда": "wednesday",
#                     "Четверг": "thursday", "Пятница": "friday", "Суббота": "saturday"
#                 }.get(data['day'], data['day'].lower())
#
#                 # 🔧 ПРОВЕРКА 1: Урок с таким же номером в этот день
#                 from sqlalchemy import select
#                 same_number_lesson = await session.execute(
#                     select(Schedule).where(
#                         Schedule.user_id == user_id,
#                         Schedule.day_of_week == day_en,
#                         Schedule.lesson_number == data['lesson_number']
#                     )
#                 )
#                 same_number_lesson = same_number_lesson.scalar_one_or_none()
#
#                 # 🔧 ПРОВЕРКА 2: Пересечение времени с другими уроками
#                 from sqlalchemy import or_, and_
#                 time_conflict_lessons = await session.execute(
#                     select(Schedule).where(
#                         Schedule.user_id == user_id,
#                         Schedule.day_of_week == day_en,
#                         Schedule.lesson_number != data['lesson_number'],  # Исключаем текущий номер
#                         or_(
#                             # Начало нового урока внутри существующего
#                             and_(
#                                 Schedule.start_time <= normalized_start,
#                                 Schedule.end_time > normalized_start
#                             ),
#                             # Конец нового урока внутри существующего
#                             and_(
#                                 Schedule.start_time < normalized_end,
#                                 Schedule.end_time >= normalized_end
#                             ),
#                             # Новый урок полностью содержит существующий
#                             and_(
#                                 Schedule.start_time >= normalized_start,
#                                 Schedule.end_time <= normalized_end
#                             ),
#                             # Существующий урок полностью содержит новый
#                             and_(
#                                 Schedule.start_time <= normalized_start,
#                                 Schedule.end_time >= normalized_end
#                             )
#                         )
#                     )
#                 )
#                 time_conflict_lessons = time_conflict_lessons.scalars().all()
#
#                 # 🔧 ОБРАБОТКА РЕЗУЛЬТАТОВ ПРОВЕРОК
#
#                 # Если есть пересечение времени с другими уроками
#                 if time_conflict_lessons:
#                     conflict_info = "\n".join([
#                         f"• Урок {conflict.lesson_number}: {conflict.subject} ({conflict.start_time}-{conflict.end_time})"
#                         for conflict in time_conflict_lessons
#                     ])
#
#                     await message.answer(
#                         f"❌ *Время пересекается с другими уроками!*\n\n"
#                         f"Выбранное время: *{normalized_start}-{normalized_end}*\n\n"
#                         f"*Конфликтующие уроки:*\n{conflict_info}\n\n"
#                         f"💡 *Выберите другое время или измените номер урока*",
#                         parse_mode="Markdown",
#                         reply_markup=types.ReplyKeyboardRemove()
#                     )
#                     return
#
#                 # 🔧 СОХРАНЕНИЕ УРОКА
#                 if same_number_lesson:
#                     # ЗАМЕНА: обновляем существующий урок с тем же номером
#                     same_number_lesson.subject = data['subject']
#                     same_number_lesson.classroom = data['classroom']
#                     same_number_lesson.start_time = normalized_start
#                     same_number_lesson.end_time = normalized_end
#
#                     action = "обновлен"
#                     logger.info(f"🔍 Урок №{data['lesson_number']} обновлен")
#                 else:
#                     # СОЗДАНИЕ: новый урок с новым номером
#                     schedule = Schedule(
#                         user_id=user_id,  # 🔧 ИСПОЛЬЗУЕМ user_id НАПРЯМУЮ ИЗ TELEGRAM
#                         day_of_week=day_en,
#                         lesson_number=data['lesson_number'],
#                         subject=data['subject'],
#                         classroom=data['classroom'],
#                         start_time=normalized_start,
#                         end_time=normalized_end,
#                         is_permanent=True,
#                         created_at=datetime.utcnow()
#                     )
#                     session.add(schedule)
#                     action = "добавлен"
#                     logger.info(f"🔍 Новый урок №{data['lesson_number']} создан")
#
#                 await session.commit()
#                 logger.info("🔍 Изменения сохранены в БД")
#
#                 # 🔧 СООБЩЕНИЕ ОБ УСПЕХЕ
#                 time_format_info = ""
#                 if time_text != f"{normalized_start}-{normalized_end}":
#                     time_format_info = f"\n💡 *Примечание:* Время преобразовано в '{normalized_start}-{normalized_end}'"
#
#                 success_message = (
#                     f"✅ *Урок {action}!*\n\n"
#                     f"📅 *День:* {data['day']}\n"
#                     f"🔢 *Урок:* {data['lesson_number']}\n"
#                     f"📚 *Предмет:* {data['subject']}\n"
#                     f"🏫 *Кабинет:* {data['classroom']}\n"
#                     f"🕐 *Время:* {normalized_start}-{normalized_end}"
#                     f"{time_format_info}"
#                 )
#
#                 if same_number_lesson:
#                     success_message += f"\n\n🔁 *Существующий урок с номером {data['lesson_number']} был заменен*"
#
#                 await message.answer(
#                     success_message,
#                     parse_mode="Markdown",
#                     reply_markup=types.ReplyKeyboardRemove()
#                 )
#
#             except Exception as e:
#                 logger.error(f"❌ Ошибка при сохранении в БД: {e}")
#                 await message.answer(
#                     "❌ Ошибка при сохранении урока. Попробуйте еще раз.\n\n"
#                     "Начните заново: /schedule"
#                 )
#                 await session.rollback()
#
#     except Exception as e:
#         logger.error(f"❌ Общая ошибка в process_time: {e}")
#         await message.answer(
#             "❌ Произошла ошибка. Попробуйте еще раз.\n\n"
#             "Начните заново: /schedule"
#         )
#
#     finally:
#         await state.clear()
#         logger.info("🔍 Состояние очищено")
#
#
# @router.message(Command("check_time"))
# async def check_time_availability(message: types.Message, state: FSMContext):
#     """Проверка доступности времени"""
#     await message.answer(
#         "🕐 *Проверка доступности времени*\n\n"
#         "Введите время в формате *ЧЧ:ММ-ЧЧ:ММ* и день недели,\n"
#         "чтобы проверить, свободно ли это время.\n\n"
#         "*Пример:* 08:30-09:15 понедельник",
#         parse_mode="Markdown"
#     )
#     # Здесь можно добавить состояние для проверки времени
#
#
# async def is_time_available(user_id: int, day: str, start_time: str, end_time: str,
#                             exclude_lesson_number: int = None) -> bool:
#     """Проверяет, свободно ли время для нового урока"""
#     async with db.async_session() as session:
#         from sqlalchemy import select, and_, or_
#
#         day_en = {
#             "Понедельник": "monday", "Вторник": "tuesday", "Среда": "wednesday",
#             "Четверг": "thursday", "Пятница": "friday", "Суббота": "saturday"
#         }.get(day, day.lower())
#
#         query = select(Schedule).where(
#             Schedule.user_id == user_id,
#             Schedule.day_of_week == day_en,
#             or_(
#                 # Начало нового урока внутри существующего
#                 and_(
#                     Schedule.start_time <= start_time,
#                     Schedule.end_time > start_time
#                 ),
#                 # Конец нового урока внутри существующего
#                 and_(
#                     Schedule.start_time < end_time,
#                     Schedule.end_time >= end_time
#                 ),
#                 # Новый урок полностью содержит существующий
#                 and_(
#                     Schedule.start_time >= start_time,
#                     Schedule.end_time <= end_time
#                 ),
#                 # Существующий урок полностью содержит новый
#                 and_(
#                     Schedule.start_time <= start_time,
#                     Schedule.end_time >= end_time
#                 )
#             )
#         )
#
#         if exclude_lesson_number is not None:
#             query = query.where(Schedule.lesson_number != exclude_lesson_number)
#
#         result = await session.execute(query)
#         conflicts = result.scalars().all()
#
#         return len(conflicts) == 0
# @router.message(ScheduleSetup.waiting_for_time)
# async def process_time(message: types.Message, state: FSMContext):
#     """Обработка времени и сохранение урока - ИСПРАВЛЕННАЯ ВЕРСИЯ"""
#     if message.text == "❌ Отмена":
#         await state.clear()
#         await message.answer("❌ Настройка отменена", reply_markup=types.ReplyKeyboardRemove())
#         return
#
#     if message.text == "✏️ Ввести вручную":
#         await message.answer(
#             "✏️ Введи время в формате *ЧЧ:ММ-ЧЧ:ММ*\n"
#             "*Пример:* 08:30-09:15\n\n"
#             "*Важно:* используй двоеточие и формат 24 часа",
#             reply_markup=types.ReplyKeyboardRemove(),
#             parse_mode = "Markdown"
#         )
#         return
#
#     # 🔧 УЛУЧШЕННАЯ ПРОВЕРКА ФОРМАТА ВРЕМЕНИ
#     time_text = message.text.strip()
#
#     # Очистка от эмодзи и лишних символов для кнопок
#     time_text = time_text.replace('1️⃣', '').replace('2️⃣', '').replace('3️⃣', '')
#     time_text = time_text.replace('4️⃣', '').replace('5️⃣', '').replace('6️⃣', '')
#     time_text = time_text.replace('7️⃣', '').replace('8️⃣', '').replace('✏️', '')
#     time_text = time_text.strip()
#
#     # Проверяем формат времени
#     if '-' not in time_text:
#         await message.answer(
#             "❌ *Неверный формат!*\n\n"
#             "Используй: *ЧЧ:ММ-ЧЧ:ММ*\n"
#             "*Пример:* 08:30-09:15\n"
#             "*Пример:* 9:25-10:10",
#             parse_mode="Markdown"
#         )
#         return
#
#     try:
#         start_time, end_time = time_text.split('-')
#         start_time = start_time.strip()
#         end_time = end_time.strip()
#
#         # 🔧 НОРМАЛИЗАЦИЯ ФОРМАТА ВРЕМЕНИ
#         def normalize_time(time_str):
#             """Приводит время к формату ЧЧ:ММ"""
#             if ':' not in time_str:
#                 return None
#
#             parts = time_str.split(':')
#             if len(parts) != 2:
#                 return None
#
#             hours = parts[0].zfill(2)  # Добавляем ведущий ноль если нужно
#             minutes = parts[1]
#
#             # Проверяем валидность
#             try:
#                 h = int(hours)
#                 m = int(minutes)
#                 if h < 0 or h > 23 or m < 0 or m > 59:
#                     return None
#                 return f"{hours}:{minutes}"
#             except ValueError:
#                 return None
#
#         normalized_start = normalize_time(start_time)
#         normalized_end = normalize_time(end_time)
#
#         if not normalized_start or not normalized_end:
#             await message.answer(
#                 "❌ *Неверный формат времени!*\n\n"
#                 "*Правильно:*\n"
#                 "• 08:30-09:15 ✅\n"
#                 "• 8:30-9:15 ✅\n"
#                 "• 10:20-11:05 ✅\n\n"
#                 "*Неправильно:*\n"
#                 "• 8.30-9.15 ❌\n"
#                 "• 830-915 ❌\n"
#                 "• 8-9 ❌",
#                 parse_mode="Markdown"
#             )
#             return
#
#         # Получаем данные из состояния
#         data = await state.get_data()
#
#         # 🔧 ПРОВЕРКА НА ДУБЛИКАТЫ ПЕРЕД СОХРАНЕНИЕМ
#         from app.database.models import Schedule, User
#         from sqlalchemy import select
#
#         async with db.async_session() as session:
#             # Находим пользователя
#             result = await session.execute(
#                 select(User).where(User.telegram_id == message.from_user.id)
#             )
#             user = result.scalar_one_or_none()
#
#             if not user:
#                 # Создаем нового пользователя
#                 user = User(
#                     telegram_id=message.from_user.id,
#                     username=message.from_user.username,
#                     first_name=message.from_user.first_name,
#                     last_name=message.from_user.last_name,
#                     user_type="student"
#                 )
#                 session.add(user)
#                 await session.commit()
#                 await session.refresh(user)
#
#             # 🔧 ПРОВЕРЯЕМ, НЕТ ЛИ УЖЕ ТАКОГО УРОКА
#             day_en = {
#                 "Понедельник": "monday", "Вторник": "tuesday", "Среда": "wednesday",
#                 "Четверг": "thursday", "Пятница": "friday", "Суббота": "saturday"
#             }.get(data['day'], data['day'].lower())
#
#             # Ищем дубликаты
#             duplicate_check = await session.execute(
#                 select(Schedule).where(
#                     Schedule.user_id == user.id,
#                     Schedule.day_of_week == day_en,
#                     Schedule.lesson_number == data['lesson_number']
#                 )
#             )
#             existing_lesson = duplicate_check.scalar_one_or_none()
#
#             if existing_lesson:
#                 # Обновляем существующий урок вместо создания нового
#                 existing_lesson.subject = data['subject']
#                 existing_lesson.classroom = data['classroom']
#                 existing_lesson.start_time = normalized_start
#                 existing_lesson.end_time = normalized_end
#
#                 await session.commit()
#
#                 await message.answer(
#                     f"✏️ *Урок обновлен!*\n\n"
#                     f"📅 *День:* {data['day']}\n"
#                     f"🔢 *Урок:* {data['lesson_number']}\n"
#                     f"📚 *Предмет:* {data['subject']}\n"
#                     f"🏫 *Кабинет:* {data['classroom']}\n"
#                     f"🕐 *Время:* {normalized_start}-{normalized_end}\n\n"
#                     f"Урок №{data['lesson_number']} в {data['day']} был перезаписан.",
#                     parse_mode="Markdown",
#                     reply_markup=types.ReplyKeyboardRemove()
#                 )
#             else:
#                 # Создаем новый урок
#                 schedule = Schedule(
#                     user_id=user.id,
#                     day_of_week=day_en,
#                     lesson_number=data['lesson_number'],
#                     subject=data['subject'],
#                     classroom=data['classroom'],
#                     start_time=normalized_start,
#                     end_time=normalized_end,
#                     is_permanent=True
#                 )
#                 session.add(schedule)
#                 await session.commit()
#
#                 await message.answer(
#                     f"✅ *Урок добавлен!*\n\n"
#                     f"📅 *День:* {data['day']}\n"
#                     f"🔢 *Урок:* {data['lesson_number']}\n"
#                     f"📚 *Предмет:* {data['subject']}\n"
#                     f"🏫 *Кабинет:* {data['classroom']}\n"
#                     f"🕐 *Время:* {normalized_start}-{normalized_end}\n\n"
#                     f"Можешь добавить еще уроки через /schedule",
#                     parse_mode="Markdown",
#                     reply_markup=types.ReplyKeyboardRemove()
#                 )
#
#     except Exception as e:
#         logger.error(f"Ошибка сохранения урока: {e}")
#         await message.answer(
#             "❌ Ошибка при сохранении. Попробуй еще раз.\n\n"
#             "Начни заново: /schedule"
#         )
#
#     await state.clear()

@router.message(F.text == "👁️ Посмотреть расписание")
async def show_schedule(message: types.Message):
    """Показывает расписание пользователя"""
    async with db.async_session() as session:
        try:
            from sqlalchemy import select

            # 🔧 ИСПОЛЬЗУЕМ user_id НАПРЯМУЮ ИЗ TELEGRAM
            user_id = message.from_user.id

            # Получаем расписание пользователя напрямую по user_id
            schedules = await session.execute(
                select(Schedule).where(Schedule.user_id == user_id)
                .order_by(Schedule.day_of_week, Schedule.lesson_number)
            )
            schedules = schedules.scalars().all()

            if not schedules:
                await message.answer(
                    "📅 У вас пока нет расписания.\n\n"
                    "Добавьте уроки через меню '📝 Добавить уроки'"
                )
                return

            # Группируем по дням (используем английские названия из базы)
            days = {}
            for schedule in schedules:
                if schedule.day_of_week not in days:
                    days[schedule.day_of_week] = []
                days[schedule.day_of_week].append(schedule)

            # Формируем сообщение с правильным сопоставлением дней
            schedule_text = "📅 <b>Ваше расписание:</b>\n\n"

            # Сопоставление английских и русских названий дней
            day_names = {
                "monday": "ПОНЕДЕЛЬНИК",
                "tuesday": "ВТОРНИК",
                "wednesday": "СРЕДА",
                "thursday": "ЧЕТВЕРГ",
                "friday": "ПЯТНИЦА",
                "saturday": "СУББОТА"
            }

            # Порядок дней для отображения
            day_order = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday"]

            for day_en in day_order:
                if day_en in days:
                    day_ru = day_names.get(day_en, day_en.upper())
                    schedule_text += f"<b>{day_ru}:</b>\n"

                    for lesson in sorted(days[day_en], key=lambda x: x.lesson_number):
                        schedule_text += (
                            f"{lesson.lesson_number}. {lesson.subject} "
                            f"({lesson.start_time}-{lesson.end_time}) - 🏫 {lesson.classroom}\n"
                        )
                    schedule_text += "\n"

            await message.answer(schedule_text, parse_mode="HTML")

        except Exception as e:
            logger.error(f"Error showing schedule: {e}")
            await message.answer(
                "❌ Произошла ошибка при загрузке расписания"
            )

# @router.message(F.text == "👁️ Посмотреть расписание")
# async def show_schedule(message: types.Message):
#     """Показывает расписание пользователя"""
#     async with db.async_session() as session:
#         try:
#             # 🔧 ИСПОЛЬЗУЕМ ПРАВИЛЬНЫЙ ПОИСК ПО telegram_id
#             from sqlalchemy import select
#
#             result = await session.execute(
#                 select(User).where(User.telegram_id == message.from_user.id)
#             )
#             user = result.scalar_one_or_none()
#
#             if not user:
#                 await message.answer(
#                     "❌ Пользователь не найден. Используйте /start для регистрации\n\n"
#                     "💡 <b>Если вы уже регистрировались:</b>\n"
#                     "1. Используйте /start\n"
#                     "2. Или подождите, система обновится автоматически",
#                     parse_mode="HTML"
#                 )
#                 return
#
#             # Получаем расписание пользователя
#             schedules = await session.execute(
#                 select(Schedule).where(Schedule.user_id == user.id).order_by(Schedule.day_of_week,
#                                                                              Schedule.lesson_number)
#             )
#             schedules = schedules.scalars().all()
#
#             if not schedules:
#                 await message.answer(
#                     "📅 У вас пока нет расписания.\n\n"
#                     "Добавьте уроки через меню '📝 Добавить уроки'"
#                 )
#                 return
#
#             # Группируем по дням
#             days = {}
#             for schedule in schedules:
#                 if schedule.day_of_week not in days:
#                     days[schedule.day_of_week] = []
#                 days[schedule.day_of_week].append(schedule)
#
#             # Формируем сообщение
#             schedule_text = "📅 <b>Ваше расписание:</b>\n\n"
#
#             day_order = ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота"]
#
#             for day in day_order:
#                 if day in days:
#                     schedule_text += f"<b>{day}:</b>\n"
#                     for lesson in sorted(days[day], key=lambda x: x.lesson_number):
#                         schedule_text += (
#                             f"{lesson.lesson_number}. {lesson.subject} "
#                             f"({lesson.start_time}-{lesson.end_time}) - 🏫 {lesson.classroom}\n"
#                         )
#                     schedule_text += "\n"
#
#             await message.answer(schedule_text, parse_mode="HTML")
#
#         except Exception as e:
#             logger.error(f"Error showing schedule: {e}")
#             await message.answer(
#                 "❌ Произошла ошибка при загрузке расписания.\n\n"
#                 "💡 <b>Попробуйте:</b>\n"
#                 "• Использовать /start\n"
#                 "• Добавить расписание заново\n"
#                 "• Подождать несколько минут",
#                 parse_mode="HTML"
#             )
#

# @router.message(F.text == "🕒 Сегодня")
# async def show_today_schedule(message: types.Message):
#     """Показывает расписание на сегодня"""
#     from datetime import datetime
#     days = ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота"]
#     today = datetime.now().weekday()
#
#     if today >= len(days):
#         await message.answer("📅 Сегодня выходной!")
#         return
#
#     today_name = days[today]
#
#     async with db.async_session() as session:
#         try:
#             # 🔧 ПРАВИЛЬНЫЙ ПОИСК ПОЛЬЗОВАТЕЛЯ
#             from sqlalchemy import select
#
#             result = await session.execute(
#                 select(User).where(User.telegram_id == message.from_user.id)
#             )
#             user = result.scalar_one_or_none()
#
#             if not user:
#                 await message.answer("❌ Сначала зарегистрируйтесь с помощью /start")
#                 return
#
#             # Получаем расписание на сегодня
#             schedules = await session.execute(
#                 select(Schedule).where(
#                     Schedule.user_id == user.id,
#                     Schedule.day_of_week == today_name
#                 ).order_by(Schedule.lesson_number)
#             )
#             schedules = schedules.scalars().all()
#
#             if not schedules:
#                 await message.answer(f"📅 На {today_name.lower()} у вас нет уроков!")
#                 return
#
#             schedule_text = f"📅 <b>Расписание на {today_name.lower()}:</b>\n\n"
#
#             for lesson in schedules:
#                 schedule_text += (
#                     f"{lesson.lesson_number}. {lesson.subject} "
#                     f"({lesson.start_time}-{lesson.end_time}) - 🏫 {lesson.classroom}\n"
#                 )
#
#             # Проверяем временные изменения
#             changes = await session.execute(
#                 select(TemporaryChange).where(TemporaryChange.change_date == datetime.now().date())
#             )
#             changes = changes.scalars().all()
#
#             if changes:
#                 schedule_text += "\n🔔 <b>Временные изменения:</b>\n"
#                 for change in changes:
#                     schedule_text += f"• {change.reason}\n"
#
#             await message.answer(schedule_text, parse_mode="HTML")
#
#         except Exception as e:
#             logger.error(f"Error showing today schedule: {e}")
#             await message.answer("❌ Ошибка при загрузке расписания на сегодня.")
@router.message(F.text == "🕒 Сегодня")
async def show_today_schedule(message: types.Message):
    """Показывает расписание на сегодня"""
    from datetime import datetime

    # Сопоставление дней недели
    day_mapping = {
        0: "monday",  # Понедельник
        1: "tuesday",  # Вторник
        2: "wednesday",  # Среда
        3: "thursday",  # Четверг
        4: "friday",  # Пятница
        5: "saturday",  # Суббота
        6: "sunday"  # Воскресенье
    }

    day_names_ru = {
        "monday": "понедельник",
        "tuesday": "вторник",
        "wednesday": "среду",
        "thursday": "четверг",
        "friday": "пятницу",
        "saturday": "субботу",
        "sunday": "воскресенье"
    }

    today_weekday = datetime.now().weekday()
    today_en = day_mapping.get(today_weekday, "monday")
    today_ru = day_names_ru.get(today_en, "понедельник")

    async with db.async_session() as session:
        try:
            # 🔧 ИСПОЛЬЗУЕМ user_id НАПРЯМУЮ
            user_id = message.from_user.id

            # Получаем расписание на сегодня
            schedules = await session.execute(
                select(Schedule).where(
                    Schedule.user_id == user_id,
                    Schedule.day_of_week == today_en
                ).order_by(Schedule.lesson_number)
            )
            schedules = schedules.scalars().all()

            if not schedules:
                await message.answer(f"📅 На {today_ru} у вас нет уроков!")
                return

            schedule_text = f"📅 <b>Расписание на {today_ru}:</b>\n\n"

            for lesson in schedules:
                schedule_text += (
                    f"{lesson.lesson_number}. {lesson.subject} "
                    f"({lesson.start_time}-{lesson.end_time}) - 🏫 {lesson.classroom}\n"
                )

            await message.answer(schedule_text, parse_mode="HTML")

        except Exception as e:
            logger.error(f"Error showing today schedule: {e}")
            await message.answer("❌ Ошибка при загрузке расписания на сегодня.")

# from aiogram import Router, types, F
# from aiogram.filters import Command
# from aiogram.fsm.context import FSMContext
# from aiogram.fsm.state import State, StatesGroup
# import logging
# from datetime import datetime
#
# from app.database.database import db
# from app.database.models import Schedule, Subject, User
# from app.keyboards.main_menu import get_main_menu, get_schedule_keyboard
# from app.services.giga_chat import giga_chat_service
#
# router = Router()
# logger = logging.getLogger(__name__)
#
#
# class ScheduleSetup(StatesGroup):
#     waiting_for_day = State()
#     waiting_for_lesson_number = State()
#     waiting_for_subject = State()
#     waiting_for_classroom = State()
#     waiting_for_time = State()
#
#
# @router.message(F.text == "📅 Настроить расписание")
# @router.message(Command("schedule"))
# async def schedule_menu(message: types.Message):
#     """Меню расписания"""
#     await message.answer(
#         "📅 Управление расписанием\n\n"
#         "Вы можете:\n"
#         "• 📝 Добавить уроки\n"
#         "• 👁️ Посмотреть расписание\n"
#         "• ✏️ Изменить расписание\n"
#         "• 🕒 Добавить временные изменения\n"
#         "• 🗑️ Удалить уроки",
#         reply_markup=get_schedule_keyboard()
#     )
#
#
# @router.message(F.text == "👁️ Посмотреть расписание")
# async def show_schedule(message: types.Message):
#     """Показывает расписание пользователя"""
#     async with db.async_session() as session:
#         from sqlalchemy import select
#
#         # Находим пользователя
#         result = await session.execute(
#             select(User).where(User.telegram_id == message.from_user.id)
#         )
#         user = result.scalar_one_or_none()
#
#         if not user:
#             await message.answer("❌ Сначала зарегистрируйтесь с помощью /start")
#             return
#
#         # Получаем расписание
#         result = await session.execute(
#             select(Schedule, Subject)
#             .join(Subject, Schedule.subject_id == Subject.id)
#             .where(Schedule.user_id == user.id)
#             .order_by(Schedule.day_of_week, Schedule.lesson_number)
#         )
#         schedules = result.all()
#
#         if not schedules:
#             await message.answer(
#                 "📅 У вас пока нет расписания.\n\n"
#                 "Добавьте уроки через меню '📝 Добавить уроки'"
#             )
#             return
#
#         # Форматируем расписание
#         schedule_text = "📅 <b>Ваше расписание:</b>\n\n"
#         days = {}
#
#         for schedule, subject in schedules:
#             day_ru = {
#                 "monday": "Понедельник", "tuesday": "Вторник", "wednesday": "Среда",
#                 "thursday": "Четверг", "friday": "Пятница", "saturday": "Суббота"
#             }.get(schedule.day_of_week, schedule.day_of_week)
#
#             if day_ru not in days:
#                 days[day_ru] = []
#             days[day_ru].append((schedule, subject))
#
#         day_order = ["Понедельник", "Вторник", "Среда", "Четверг", "Пятница", "Суббота"]
#
#         for day in day_order:
#             if day in days:
#                 schedule_text += f"<b>{day}:</b>\n"
#                 for lesson, subject in sorted(days[day], key=lambda x: x[0].lesson_number):
#                     schedule_text += (
#                         f"{lesson.lesson_number}. {subject.name} "
#                         f"({lesson.start_time}-{lesson.end_time}) - 🏫 {lesson.classroom}\n"
#                     )
#                 schedule_text += "\n"
#
#         await message.answer(schedule_text, parse_mode="HTML")
#
#
# @router.message(F.text == "📍 Где следующий урок?")
# async def next_lesson(message: types.Message):
#     """Показывает следующий урок"""
#     response = await giga_chat_service.get_schedule_response("Где следующий урок?", message.from_user.id)
#     await message.answer(response, parse_mode="HTML")
#
#
# @router.message(F.text == "🕒 Сейчас")
# async def current_lesson(message: types.Message):
#     """Показывает текущий урок"""
#     response = await giga_chat_service.get_schedule_response("Какой сейчас урок?", message.from_user.id)
#     await message.answer(response, parse_mode="HTML")
#
#
# @router.message(F.text.in_(["📝 Добавить уроки", "✏️ Изменить расписание"]))
# async def start_schedule_setup(message: types.Message, state: FSMContext):
#     """Начало настройки расписания"""
#     days_keyboard = types.ReplyKeyboardMarkup(
#         keyboard=[
#             [types.KeyboardButton(text="Понедельник"), types.KeyboardButton(text="Вторник")],
#             [types.KeyboardButton(text="Среда"), types.KeyboardButton(text="Четверг")],
#             [types.KeyboardButton(text="Пятница"), types.KeyboardButton(text="Суббота")],
#             [types.KeyboardButton(text="🔙 Назад")]
#         ],
#         resize_keyboard=True
#     )
#
#     await message.answer(
#         "Выберите день недели для добавления урока:",
#         reply_markup=days_keyboard
#     )
#     await state.set_state(ScheduleSetup.waiting_for_day)
#
#
# @router.message(ScheduleSetup.waiting_for_day)
# async def process_day(message: types.Message, state: FSMContext):
#     """Обрабатывает выбранный день"""
#     if message.text == "🔙 Назад":
#         await state.clear()
#         await schedule_menu(message)
#         return
#
#     day_map = {
#         "Понедельник": "monday", "Вторник": "tuesday", "Среда": "wednesday",
#         "Четверг": "thursday", "Пятница": "friday", "Суббота": "saturday"
#     }
#
#     day_en = day_map.get(message.text)
#     if not day_en:
#         await message.answer("❌ Выберите день из списка")
#         return
#
#     await state.update_data(day=day_en)
#
#     lesson_keyboard = types.ReplyKeyboardMarkup(
#         keyboard=[
#             [types.KeyboardButton(text="1"), types.KeyboardButton(text="2"), types.KeyboardButton(text="3")],
#             [types.KeyboardButton(text="4"), types.KeyboardButton(text="5"), types.KeyboardButton(text="6")],
#             [types.KeyboardButton(text="7"), types.KeyboardButton(text="8"), types.KeyboardButton(text="🔙 Назад")]
#         ],
#         resize_keyboard=True
#     )
#
#     await message.answer("Выберите номер урока:", reply_markup=lesson_keyboard)
#     await state.set_state(ScheduleSetup.waiting_for_lesson_number)
#
#
# # ... остальные обработчики процесса настройки расписания
#
# @router.message(F.text)
# async def handle_schedule_questions(message: types.Message):
#     """Обрабатывает текстовые вопросы о расписании"""
#     # Пропускаем команды и кнопки меню
#     if (message.text.startswith('/') or
#             message.text in ["📅 Настроить расписание", "👁️ Посмотреть расписание", "🕒 Сейчас",
#                              "📍 Где следующий урок?"]):
#         return
#
#     # Определяем учебные вопросы
#     schedule_keywords = ['расписание', 'урок', 'занятие', 'кабинет', 'когда', 'во сколько', 'что дальше', 'где']
#     text_lower = message.text.lower()
#
#     if any(keyword in text_lower for keyword in schedule_keywords):
#         response = await giga_chat_service.get_schedule_response(message.text, message.from_user.id)
#         await message.answer(response, parse_mode="HTML")