# import logging
# from aiogram import Router, types, F
# from aiogram.fsm.context import FSMContext
# from aiogram.fsm.state import State, StatesGroup
# from datetime import datetime
# from sqlalchemy import select, and_
# import pandas as pd
# import io
#
# from app.database.database import db
# from app.database.models import Schedule, User
# from app.keyboards.main_menu import get_teacher_menu
#
# router = Router()
# logger = logging.getLogger(__name__)
#
#
# class ScheduleUpload(StatesGroup):
#     waiting_for_schedule_file = State()
#     waiting_for_class_selection = State()
#
#
# @router.message(F.text == "📁 Загрузить расписание")
# async def upload_schedule_start(message: types.Message, state: FSMContext):
#     """Начало загрузки расписания для учителей"""
#     async with db.async_session() as session:
#         result = await session.execute(
#             select(User).where(User.telegram_id == message.from_user.id)
#         )
#         user = result.scalar_one_or_none()
#
#     if not user or user.role != "teacher":
#         await message.answer("❌ Эта функция доступна только учителям.")
#         return
#
#     await message.answer(
#         "📤 <b>Загрузите Excel файл с расписанием</b>\n\n"
#         "<b>Требования к файлу:</b>\n"
#         "• Форматы: .xlsx, .xls\n"
#         "• Столбцы: 'День', 'НомерУрока', 'Предмет', 'Кабинет', 'Класс'\n"
#         "• День: Понедельник, Вторник, Среда, Четверг, Пятница, Суббота\n\n"
#         "<b>Пример структуры:</b>\n"
#         "| День       | НомерУрока | Предмет   | Кабинет | Класс |\n"
#         "|------------|------------|-----------|---------|-------|\n"
#         "| Понедельник | 1         | Математика | 101     | 10А   |",
#         parse_mode="HTML",
#         reply_markup=types.ReplyKeyboardMarkup(
#             keyboard=[[types.KeyboardButton(text="🔙 Отмена")]],
#             resize_keyboard=True
#         )
#     )
#     await state.set_state(ScheduleUpload.waiting_for_schedule_file)
#
#
# @router.message(ScheduleUpload.waiting_for_schedule_file, F.document)
# async def process_schedule_file(message: types.Message, state: FSMContext):
#     """Обработка загруженного Excel файла с расписанием"""
#     file_extension = message.document.file_name.split('.')[-1].lower()
#
#     if file_extension not in ['xlsx', 'xls']:
#         await message.answer(
#             "❌ Неверный формат файла. Ожидается Excel файл (.xlsx, .xls)",
#             reply_markup=get_teacher_menu()
#         )
#         await state.clear()
#         return
#
#     try:
#         # Скачиваем файл
#         file_id = message.document.file_id
#         file = await message.bot.get_file(file_id)
#
#         # Читаем файл в память
#         file_content = io.BytesIO()
#         await message.bot.download_file(file.file_path, file_content)
#         file_content.seek(0)
#
#         # Читаем Excel файл
#         df = pd.read_excel(file_content)
#
#         # Проверяем необходимые столбцы
#         required_columns = ['День', 'НомерУрока', 'Предмет', 'Кабинет', 'Класс']
#         missing_columns = [col for col in required_columns if col not in df.columns]
#
#         if missing_columns:
#             await message.answer(
#                 f"❌ В файле отсутствуют необходимые столбцы: {', '.join(missing_columns)}\n"
#                 f"Нужные столбцы: {', '.join(required_columns)}",
#                 reply_markup=get_teacher_menu()
#             )
#             await state.clear()
#             return
#
#         # Сохраняем данные в состоянии
#         schedule_data = df.to_dict('records')
#         await state.update_data(schedule_data=schedule_data)
#
#         # Получаем список уникальных классов из файла
#         unique_classes = df['Класс'].unique().tolist()
#
#         # Создаем клавиатуру для выбора класса
#         keyboard_buttons = []
#         for class_name in unique_classes:
#             keyboard_buttons.append([types.KeyboardButton(text=str(class_name))])
#         keyboard_buttons.append([types.KeyboardButton(text="🔙 Отмена")])
#
#         keyboard = types.ReplyKeyboardMarkup(
#             keyboard=keyboard_buttons,
#             resize_keyboard=True
#         )
#
#         await message.answer(
#             f"📊 <b>Файл успешно загружен!</b>\n\n"
#             f"Найдено {len(schedule_data)} записей\n"
#             f"Классы: {', '.join(map(str, unique_classes))}\n\n"
#             f"Выберите класс для сохранения расписания:",
#             parse_mode="HTML",
#             reply_markup=keyboard
#         )
#         await state.set_state(ScheduleUpload.waiting_for_class_selection)
#
#     except Exception as e:
#         logger.error(f"Ошибка при обработке Excel файла: {e}")
#         await message.answer(
#             f"❌ Ошибка при обработке файла: {str(e)}",
#             reply_markup=get_teacher_menu()
#         )
#         await state.clear()
#
#
# @router.message(ScheduleUpload.waiting_for_class_selection)
# async def process_class_selection(message: types.Message, state: FSMContext):
#     """Обработка выбора класса для сохранения расписания"""
#     if message.text == "🔙 Отмена":
#         await state.clear()
#         await message.answer("❌ Загрузка отменена.", reply_markup=get_teacher_menu())
#         return
#
#     selected_class = message.text
#     data = await state.get_data()
#     schedule_data = data['schedule_data']
#
#     try:
#         # Фильтруем данные по выбранному классу
#         class_schedule = [item for item in schedule_data if str(item['Класс']) == selected_class]
#
#         if not class_schedule:
#             await message.answer(
#                 f"❌ Для класса {selected_class} не найдено расписания в файле.",
#                 reply_markup=get_teacher_menu()
#             )
#             await state.clear()
#             return
#
#         # Сохраняем расписание в базу данных
#         async with db.async_session() as session:
#             # Получаем пользователя (учителя)
#             user_result = await session.execute(
#                 select(User).where(User.telegram_id == message.from_user.id)
#             )
#             teacher = user_result.scalar_one_or_none()
#
#             if not teacher:
#                 await message.answer("❌ Пользователь не найден.")
#                 await state.clear()
#                 return
#
#             # Удаляем старое расписание для этого класса
#             await session.execute(
#                 Schedule.__table__.delete().where(
#                     and_(
#                         Schedule.class_name == selected_class,
#                         Schedule.is_common == True
#                     )
#                 )
#             )
#
#             # Добавляем новое расписание
#             for item in class_schedule:
#                 # Генерируем время урока
#                 start_time, end_time = generate_lesson_time(item['НомерУрока'])
#
#                 # Преобразуем день на английский
#                 day_en = {
#                     "Понедельник": "monday", "Вторник": "tuesday", "Среда": "wednesday",
#                     "Четверг": "thursday", "Пятница": "friday", "Суббота": "saturday"
#                 }.get(item['День'], item['День'].lower())
#
#                 schedule = Schedule(
#                     user_id=teacher.id,
#                     day_of_week=day_en,
#                     lesson_number=int(item['НомерУрока']),
#                     subject=item['Предмет'],
#                     classroom=str(item['Кабинет']),
#                     start_time=start_time,
#                     end_time=end_time,
#                     teacher=teacher.first_name or "Учитель",
#                     is_common=True,
#                     class_name=selected_class,
#                     created_at=datetime.utcnow()
#                 )
#                 session.add(schedule)
#
#             await session.commit()
#
#         await message.answer(
#             f"✅ <b>Расписание для класса {selected_class} успешно обновлено!</b>\n\n"
#             f"📊 Загружено {len(class_schedule)} уроков\n"
#             f"👨‍🏫 Ответственный: вы\n\n"
#             f"Теперь ученики класса {selected_class} могут просматривать расписание.",
#             parse_mode="HTML",
#             reply_markup=get_teacher_menu()
#         )
#
#     except Exception as e:
#         logger.error(f"Ошибка при сохранении расписания: {e}")
#         await message.answer(
#             f"❌ Ошибка при сохранении расписания: {str(e)}",
#             reply_markup=get_teacher_menu()
#         )
#     finally:
#         await state.clear()
#
#
# def generate_lesson_time(lesson_number: int) -> tuple[str, str]:
#     """Генерирует время урока по номеру"""
#     lesson_times = {
#         1: ("08:30", "09:15"),
#         2: ("09:25", "10:10"),
#         3: ("10:20", "11:05"),
#         4: ("11:15", "12:00"),
#         5: ("12:10", "12:55"),
#         6: ("13:05", "13:50"),
#         7: ("14:00", "14:45"),
#         8: ("14:55", "15:40")
#     }
#     return lesson_times.get(lesson_number, ("08:30", "09:15"))