import logging
import pandas as pd
import io
from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import BufferedInputFile

from app.database.database import db
from app.database.models import User, Schedule
from app.keyboards.main_menu import get_teacher_menu
from app.handlers.workload import *

router = Router()
logger = logging.getLogger(__name__)


class TeacherManagement(StatesGroup):
    waiting_for_student_id = State()
    waiting_for_class_name = State()
    waiting_for_schedule_file = State()


@router.message(F.text == "👥 Управление классом")
async def manage_class(message: types.Message):
    """Управление классом/группой"""
    keyboard = types.ReplyKeyboardMarkup(
        keyboard=[
            [types.KeyboardButton(text="➕ Добавить ученика")],
            [types.KeyboardButton(text="👥 Список учеников")],
            [types.KeyboardButton(text="🗑️ Удалить ученика")],
            [types.KeyboardButton(text="🔙 Назад")]
        ],
        resize_keyboard=True
    )

    await message.answer(
        "👥 <b>Управление классом/группой</b>\n\n"
        "Вы можете:\n"
        "• Добавить ученика по ID\n"
        "• Просмотреть список учеников\n"
        "• Удалить ученика из класса",
        parse_mode="HTML",
        reply_markup=keyboard
    )


@router.message(F.text == "➕ Добавить ученика")
async def add_student_start(message: types.Message, state: FSMContext):
    """Начало добавления ученика"""
    await message.answer(
        "📝 <b>Добавление ученика</b>\n\n"
        "Введите ID ученика/студента:",
        parse_mode="HTML",
        reply_markup=types.ReplyKeyboardRemove()
    )
    await state.set_state(TeacherManagement.waiting_for_student_id)


@router.message(TeacherManagement.waiting_for_student_id)
async def add_student_process(message: types.Message, state: FSMContext):
    """Обработка добавления ученика"""
    try:
        student_id = int(message.text)

        async with db.async_session() as session:
            from sqlalchemy import select

            # Находим учителя
            teacher_result = await session.execute(
                select(User).where(User.telegram_id == message.from_user.id)
            )
            teacher = teacher_result.scalar_one_or_none()

            if not teacher or teacher.role != "teacher":
                await message.answer("❌ Вы не являетесь учителем")
                await state.clear()
                return

            # Находим ученика
            student_result = await session.execute(
                select(User).where(User.telegram_id == student_id)
            )
            student = student_result.scalar_one_or_none()

            if not student:
                await message.answer("❌ Ученик с таким ID не найден")
                await state.clear()
                return

            # Добавляем ученика к учителю
            if student not in teacher.students:
                teacher.students.append(student)
                await session.commit()

                await message.answer(
                    f"✅ <b>Ученик добавлен!</b>\n\n"
                    f"👤 Имя: {student.first_name} {student.last_name or ''}\n"
                    f"🎯 Роль: {student.role}\n"
                    f"🏫 Класс/группа: {student.class_name or student.group_name or 'Не указан'}",
                    parse_mode="HTML",
                    reply_markup=get_teacher_menu()
                )
            else:
                await message.answer("❌ Этот ученик уже в вашем классе")

    except ValueError:
        await message.answer("❌ ID должен быть числом. Попробуйте снова:")
        return
    except Exception as e:
        logger.error(f"Ошибка добавления ученика: {e}")
        await message.answer("❌ Ошибка при добавлении ученика")

    await state.clear()


@router.message(F.text == "👥 Список учеников")
async def show_students_list(message: types.Message):
    """Показать список учеников"""
    async with db.async_session() as session:
        from sqlalchemy import select

        # Находим учителя и его учеников
        teacher_result = await session.execute(
            select(User).where(User.telegram_id == message.from_user.id)
        )
        teacher = teacher_result.scalar_one_or_none()

        if not teacher or teacher.role != "teacher":
            await message.answer("❌ Вы не являетесь учителем")
            return

        if not teacher.students:
            await message.answer("📭 В вашем классе пока нет учеников")
            return

        students_list = "👥 <b>Ваши ученики:</b>\n\n"
        for i, student in enumerate(teacher.students, 1):
            role_emoji = "🏫" if student.role == "schoolboy" else "🎓"
            students_list += (
                f"{i}. {role_emoji} {student.first_name} {student.last_name or ''}\n"
                f"   ID: <code>{student.telegram_id}</code>\n"
                f"   Класс/группа: {student.class_name or student.group_name or 'Не указан'}\n\n"
            )

        await message.answer(students_list, parse_mode="HTML")


@router.message(F.text == "📁 Загрузить расписание")
async def upload_schedule_start(message: types.Message, state: FSMContext):
    """Начало загрузки расписания из файла"""
    await message.answer(
        "📁 <b>Загрузка расписания из файла</b>\n\n"
        "Поддерживаемые форматы:\n"
        "• Excel (.xlsx, .xls)\n"
        "• PDF (.pdf)\n\n"
        "Отправьте файл с расписанием:",
        parse_mode="HTML"
    )
    await state.set_state(TeacherManagement.waiting_for_schedule_file)


@router.message(TeacherManagement.waiting_for_schedule_file)
async def upload_schedule_process(message: types.Message, state: FSMContext):
    """Обработка загруженного файла с расписанием"""
    if not message.document:
        await message.answer("❌ Пожалуйста, отправьте файл")
        return

    file_extension = message.document.file_name.split('.')[-1].lower()

    if file_extension not in ['xlsx', 'xls', 'pdf']:
        await message.answer("❌ Поддерживаются только Excel и PDF файлы")
        return

    try:
        # Скачиваем файл
        file = await message.bot.get_file(message.document.file_id)
        file_path = file.file_path

        downloaded_file = await message.bot.download_file(file_path)
        file_content = downloaded_file.read()

        if file_extension in ['xlsx', 'xls']:
            await process_excel_schedule(message, file_content)
        else:
            await process_pdf_schedule(message, file_content)

    except Exception as e:
        logger.error(f"Ошибка обработки файла: {e}")
        await message.answer("❌ Ошибка при обработке файла")

    await state.clear()


async def process_excel_schedule(message: types.Message, file_content: bytes):
    """Обработка Excel файла с расписанием"""
    try:
        # Читаем Excel файл
        excel_data = pd.read_excel(io.BytesIO(file_content))

        # Здесь должна быть логика парсинга Excel файла
        # Это упрощенный пример - нужно адаптировать под ваш формат файла

        await message.answer(
            "✅ <b>Файл успешно обработан!</b>\n\n"
            "📝 В текущей версии парсинг Excel файлов находится в разработке.\n"
            "Скоро вы сможете загружать расписание из Excel файлов!",
            parse_mode="HTML",
            reply_markup=get_teacher_menu()
        )

    except Exception as e:
        logger.error(f"Ошибка парсинга Excel: {e}")
        await message.answer("❌ Ошибка при чтении Excel файла")


async def process_pdf_schedule(message: types.Message, file_content: bytes):
    """Обработка PDF файла с расписанием"""
    await message.answer(
        "✅ <b>PDF файл получен!</b>\n\n"
        "📝 В текущей версии парсинг PDF файлов находится в разработке.\n"
        "Скоро вы сможете загружать расписание из PDF файлов!",
        parse_mode="HTML",
        reply_markup=get_teacher_menu()
    )


@router.message(F.text == "🔄 Обновить расписание")
async def update_common_schedule(message: types.Message):
    """Обновление общего расписания для класса"""
    async with db.async_session() as session:
        from sqlalchemy import select

        # Находим учителя
        teacher_result = await session.execute(
            select(User).where(User.telegram_id == message.from_user.id)
        )
        teacher = teacher_result.scalar_one_or_none()

        if not teacher or teacher.role != "teacher":
            await message.answer("❌ Вы не являетесь учителем")
            return

        # Здесь логика применения общего расписания ко всем ученикам
        # Это упрощенный пример

        await message.answer(
            "🔄 <b>Обновление расписания класса</b>\n\n"
            "📝 В текущей версии эта функция находится в разработке.\n"
            "Скоро вы сможете обновлять расписание для всего класса!",
            parse_mode="HTML"
        )