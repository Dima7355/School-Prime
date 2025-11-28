# import logging
# from aiogram import Router, types, F
# from datetime import datetime
# from sqlalchemy import select, and_
#
# from app.database.database import db
# from app.database.models import Schedule, User
#
# router = Router()
# logger = logging.getLogger(__name__)
#
#
# @router.message(F.text == "👁️ Посмотреть расписание")
# async def show_schedule(message: types.Message):
#     """Показывает расписание пользователя"""
#     async with db.async_session() as session:
#         try:
#             # Получаем пользователя
#             user_result = await session.execute(
#                 select(User).where(User.telegram_id == message.from_user.id)
#             )
#             user = user_result.scalar_one_or_none()
#
#             if not user:
#                 await message.answer("❌ Сначала зарегистрируйтесь с помощью /start")
#                 return
#
#             # Получаем расписание пользователя
#             schedules = await session.execute(
#                 select(Schedule).where(Schedule.user_id == user.id)
#                 .order_by(Schedule.day_of_week, Schedule.lesson_number)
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
#             # Сопоставление английских и русских названий дней
#             day_names = {
#                 "monday": "ПОНЕДЕЛЬНИК",
#                 "tuesday": "ВТОРНИК",
#                 "wednesday": "СРЕДА",
#                 "thursday": "ЧЕТВЕРГ",
#                 "friday": "ПЯТНИЦА",
#                 "saturday": "СУББОТА"
#             }
#
#             # Порядок дней для отображения
#             day_order = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday"]
#
#             for day_en in day_order:
#                 if day_en in days:
#                     day_ru = day_names.get(day_en, day_en.upper())
#                     schedule_text += f"<b>{day_ru}:</b>\n"
#
#                     for lesson in sorted(days[day_en], key=lambda x: x.lesson_number):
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
#             await message.answer("❌ Произошла ошибка при загрузке расписания")
#
#
# @router.message(F.text == "🕒 Сегодня")
# async def show_today_schedule(message: types.Message):
#     """Показывает расписание на сегодня"""
#     from datetime import datetime
#
#     # Сопоставление дней недели
#     day_mapping = {
#         0: "monday",  # Понедельник
#         1: "tuesday",  # Вторник
#         2: "wednesday",  # Среда
#         3: "thursday",  # Четверг
#         4: "friday",  # Пятница
#         5: "saturday",  # Суббота
#         6: "sunday"  # Воскресенье
#     }
#
#     day_names_ru = {
#         "monday": "понедельник",
#         "tuesday": "вторник",
#         "wednesday": "среду",
#         "thursday": "четверг",
#         "friday": "пятницу",
#         "saturday": "субботу",
#         "sunday": "воскресенье"
#     }
#
#     today_weekday = datetime.now().weekday()
#     today_en = day_mapping.get(today_weekday, "monday")
#     today_ru = day_names_ru.get(today_en, "понедельник")
#
#     async with db.async_session() as session:
#         try:
#             # Получаем пользователя
#             user_result = await session.execute(
#                 select(User).where(User.telegram_id == message.from_user.id)
#             )
#             user = user_result.scalar_one_or_none()
#
#             if not user:
#                 await message.answer("❌ Сначала зарегистрируйтесь с помощью /start")
#                 return
#
#             # Получаем расписание на сегодня
#             schedules = await session.execute(
#                 select(Schedule).where(
#                     Schedule.user_id == user.id,
#                     Schedule.day_of_week == today_en
#                 ).order_by(Schedule.lesson_number)
#             )
#             schedules = schedules.scalars().all()
#
#             if not schedules:
#                 await message.answer(f"📅 На {today_ru} у вас нет уроков!")
#                 return
#
#             schedule_text = f"📅 <b>Расписание на {today_ru}:</b>\n\n"
#
#             for lesson in schedules:
#                 schedule_text += (
#                     f"{lesson.lesson_number}. {lesson.subject} "
#                     f"({lesson.start_time}-{lesson.end_time}) - 🏫 {lesson.classroom}\n"
#                 )
#
#             await message.answer(schedule_text, parse_mode="HTML")
#
#         except Exception as e:
#             logger.error(f"Error showing today schedule: {e}")
#             await message.answer("❌ Ошибка при загрузке расписания на сегодня.")