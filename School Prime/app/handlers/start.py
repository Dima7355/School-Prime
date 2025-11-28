
# from aiogram import Router, types, F
# from aiogram.filters import Command
# from aiogram.fsm.context import FSMContext
# from aiogram.fsm.state import State, StatesGroup
#
# from app.keyboards.main_menu import get_main_menu, get_role_keyboard, get_teacher_menu, get_student_menu, \
#     get_schoolboy_menu
# from app.database.database import db
# from app.database.models import User
#
# router = Router()
#
#
# class UserRegistration(StatesGroup):
#     waiting_for_grade = State()
#
#
# class RoleSelection(StatesGroup):
#     waiting_for_role = State()
#     waiting_for_class_name = State()
#     waiting_for_group_name = State()
#
#
# @router.message(Command("start"))
# async def cmd_start(message: types.Message, state: FSMContext):
#     """Начало работы с ботом - выбор роли"""
#     await state.clear()
#
#     async with db.async_session() as session:
#         from sqlalchemy import select
#
#         # Проверяем, есть ли уже пользователь
#         result = await session.execute(
#             select(User).where(User.telegram_id == message.from_user.id)
#         )
#         user = result.scalar_one_or_none()
#
#         if user and user.role:
#             # Пользователь уже выбрал роль - показываем соответствующее меню
#             await show_role_specific_menu(message, user.role)
#             return
#
#         # Новый пользователь - предлагаем выбрать роль
#         await message.answer(
#             "👋 <b>Добро пожаловать в School Prime!</b>\n\n"
#             "📚 <b>Пожалуйста, выберите вашу роль:</b>",
#             parse_mode="HTML",
#             reply_markup=get_role_keyboard()
#         )
#         await state.set_state(RoleSelection.waiting_for_role)
#
#
# @router.message(RoleSelection.waiting_for_role)
# async def process_role_selection(message: types.Message, state: FSMContext):
#     """Обработка выбора роли"""
#     role = message.text
#
#     if role == "👨‍🎓 Школьник":
#         await message.answer(
#             "🏫 <b>Отлично! Вы школьник.</b>\n\n"
#             "📝 Введите ваш класс (например: 10А, 11Б):",
#             parse_mode="HTML",
#             reply_markup=types.ReplyKeyboardRemove()
#         )
#         await state.set_state(RoleSelection.waiting_for_class_name)
#         await state.update_data(role="schoolboy")
#
#     elif role == "🎓 Студент":
#         await message.answer(
#             "🎓 <b>Отлично! Вы студент.</b>\n\n"
#             "📝 Введите название вашей группы (например: ИС-21, ПМИ-31):",
#             parse_mode="HTML",
#             reply_markup=types.ReplyKeyboardRemove()
#         )
#         await state.set_state(RoleSelection.waiting_for_group_name)
#         await state.update_data(role="student")
#
#     elif role == "👨‍🏫 Учитель":
#         # Сразу сохраняем учителя
#         await save_user_with_role(message, "teacher", "")
#         await message.answer(
#             "👨‍🏫 <b>Отлично! Вы учитель.</b>\n\n"
#             "Теперь у вас есть доступ к управлению расписанием класса!",
#             parse_mode="HTML",
#             reply_markup=get_teacher_menu()
#         )
#         await state.clear()
#
#     else:
#         await message.answer(
#             "❌ Пожалуйста, выберите роль из предложенных вариантов:",
#             reply_markup=get_role_keyboard()
#         )
#
#
# @router.message(RoleSelection.waiting_for_class_name)
# async def process_class_name(message: types.Message, state: FSMContext):
#     """Обработка ввода названия класса"""
#     class_name = message.text.strip()
#     data = await state.get_data()
#
#     await save_user_with_role(message, data['role'], class_name)
#     await message.answer(
#         f"🏫 <b>Отлично! Вы школьник класса {class_name}.</b>\n\n"
#         f"Ваш ID: <code>{message.from_user.id}</code>\n\n"
#         f"🔑 <b>Сообщите этот ID учителю, чтобы он добавил вас в класс</b>",
#         parse_mode="HTML",
#         reply_markup=get_schoolboy_menu()
#     )
#     await state.clear()
#
#
# @router.message(RoleSelection.waiting_for_group_name)
# async def process_group_name(message: types.Message, state: FSMContext):
#     """Обработка ввода названия группы"""
#     group_name = message.text.strip()
#     data = await state.get_data()
#
#     await save_user_with_role(message, data['role'], group_name)
#     await message.answer(
#         f"🎓 <b>Отлично! Вы студент группы {group_name}.</b>\n\n"
#         f"Ваш ID: <code>{message.from_user.id}</code>\n\n"
#         f"🔑 <b>Сообщите этот ID преподавателю, чтобы он добавил вас в группу</b>",
#         parse_mode="HTML",
#         reply_markup=get_student_menu()
#     )
#     await state.clear()
#
#
# async def save_user_with_role(message: types.Message, role: str, class_or_group: str):
#     """Сохранение пользователя с выбранной ролью"""
#     async with db.async_session() as session:
#         from sqlalchemy import select
#
#         # Проверяем, есть ли уже пользователь
#         result = await session.execute(
#             select(User).where(User.telegram_id == message.from_user.id)
#         )
#         user = result.scalar_one_or_none()
#
#         if user:
#             # Обновляем существующего пользователя
#             user.role = role
#             if role == "schoolboy":
#                 user.class_name = class_or_group
#                 user.grade = class_or_group  # Сохраняем также в grade для совместимости
#             elif role == "student":
#                 user.group_name = class_or_group
#             user.user_type = "student" if role in ["schoolboy", "student"] else "teacher"
#         else:
#             # Создаем нового пользователя
#             user = User(
#                 telegram_id=message.from_user.id,
#                 username=message.from_user.username,
#                 first_name=message.from_user.first_name,
#                 last_name=message.from_user.last_name,
#                 user_type="student" if role in ["schoolboy", "student"] else "teacher",
#                 role=role,
#                 class_name=class_or_group if role == "schoolboy" else None,
#                 group_name=class_or_group if role == "student" else None,
#                 grade=class_or_group if role == "schoolboy" else None
#             )
#             session.add(user)
#
#         await session.commit()
#
#
# async def show_role_specific_menu(message: types.Message, role: str):
#     """Показ меню в зависимости от роли"""
#     if role == "schoolboy":
#         await message.answer(
#             "🏫 <b>Меню школьника</b>",
#             parse_mode="HTML",
#             reply_markup=get_schoolboy_menu()
#         )
#     elif role == "student":
#         await message.answer(
#             "🎓 <b>Меню студента</b>",
#             parse_mode="HTML",
#             reply_markup=get_student_menu()
#         )
#     elif role == "teacher":
#         await message.answer(
#             "👨‍🏫 <b>Меню учителя</b>",
#             parse_mode="HTML",
#             reply_markup=get_teacher_menu()
#         )
#     else:
#         # Если роль не распознана, предлагаем выбрать заново
#         await message.answer(
#             "👋 <b>Давайте выберем вашу роль:</b>",
#             parse_mode="HTML",
#             reply_markup=get_role_keyboard()
#         )
#
#
# @router.message(F.text == "🆔 Мой ID")
# async def show_my_id(message: types.Message):
#     """Показ ID пользователя"""
#     await message.answer(
#         f"🔑 <b>Ваш ID:</b> <code>{message.from_user.id}</code>\n\n"
#         f"📋 <b>Сообщите этот ID учителю/преподавателю</b>",
#         parse_mode="HTML"
#     )
#
#
# # Старые функции для обратной совместимости
# async def ask_grade(message: types.Message, state: FSMContext):
#     """Спрашиваем класс ученика (для обратной совместимости)"""
#     keyboard = types.ReplyKeyboardMarkup(
#         keyboard=[
#             [types.KeyboardButton(text="1 класс"), types.KeyboardButton(text="2 класс"),
#              types.KeyboardButton(text="3 класс")],
#             [types.KeyboardButton(text="4 класс"), types.KeyboardButton(text="5 класс"),
#              types.KeyboardButton(text="6 класс")],
#             [types.KeyboardButton(text="7 класс"), types.KeyboardButton(text="8 класс"),
#              types.KeyboardButton(text="9 класс")],
#             [types.KeyboardButton(text="10 класс"), types.KeyboardButton(text="11 класс"),
#              types.KeyboardButton(text="2 курс")],
#             [types.KeyboardButton(text="3 курс"), types.KeyboardButton(text="4 курс")]
#         ],
#         resize_keyboard=True
#     )
#
#     await message.answer(
#         "Выбери свой класс или курс:",
#         reply_markup=keyboard
#     )
#     await state.set_state(UserRegistration.waiting_for_grade)
#
#
# @router.message(UserRegistration.waiting_for_grade)
# async def process_grade(message: types.Message, state: FSMContext):
#     """Обрабатываем выбор класса (для обратной совместимости)"""
#     valid_grades = ["5 класс", "6 класс", "7 класс", "8 класс", "9 класс", "10 класс", "11 класс",
#                     "1 курс", "2 курс", "3 курс", "4 курс"]
#
#     if message.text not in valid_grades:
#         await message.answer("❌ Пожалуйста, выбери класс из списка")
#         return
#
#     async with db.async_session() as session:
#         # Создаем пользователя
#         user = User(
#             telegram_id=message.from_user.id,
#             username=message.from_user.username or "Не указан",
#             first_name=message.from_user.first_name or "Не указано",
#             last_name=message.from_user.last_name or "Не указано",
#             user_type="student",
#             grade=message.text,
#             role="schoolboy",
#             class_name=message.text
#         )
#
#         session.add(user)
#         await session.commit()
#
#     await message.answer(
#         f"✅ Отлично! Ты в {message.text}!\n\n"
#         f"👋 Приятно познакомиться, {message.from_user.first_name}!\n\n"
#         "Теперь давай настроим твое расписание, чтобы я мог:\n"
#         "• 📍 Подсказывать, куда идти на следующий урок\n"
#         "• 🕒 Напоминать о начале занятий\n"
#         "• ⚖️ Следить за твоей нагрузкой\n"
#         "• 🔄 Сообщать о заменах\n\n"
#         "Используй кнопки ниже для навигации:",
#         reply_markup=get_main_menu()
#     )
#     await state.clear()
#
#
# @router.message(F.text == "⚙️ Настройки")
# async def settings_menu(message: types.Message):
#     """Настройки профиля"""
#     async with db.async_session() as session:
#         from sqlalchemy import select
#
#         result = await session.execute(
#             select(User).where(User.telegram_id == message.from_user.id)
#         )
#         user = result.scalar_one_or_none()
#
#     if user:
#         keyboard = types.ReplyKeyboardMarkup(
#             keyboard=[
#                 [types.KeyboardButton(text="✏️ Изменить класс")],
#                 [types.KeyboardButton(text="🔔 Уведомления"), types.KeyboardButton(text="🔄 Сбросить данные")],
#                 [types.KeyboardButton(text="🔙 Главное меню")]
#             ],
#             resize_keyboard=True
#         )
#
#         await message.answer(
#             f"⚙️ <b>Настройки профиля</b>\n\n"
#             f"👤 <b>Имя:</b> {user.first_name}\n"
#             f"🎓 <b>Класс:</b> {user.grade or 'Не указан'}\n"
#             f"📅 <b>Зарегистрирован:</b> {user.created_at.strftime('%d.%m.%Y')}\n\n"
#             "Что хочешь изменить?",
#             parse_mode="HTML",
#             reply_markup=keyboard
#         )
#     else:
#         await message.answer("❌ Сначала зарегистрируйся с помощью /start")
#
#
# @router.message(F.text == "🔙 Главное меню")
# async def back_to_main_menu(message: types.Message):
#     """Возврат в главное меню"""
#     await message.answer("🏠 Главное меню:", reply_markup=get_main_menu())

import logging
from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from app.keyboards.main_menu import get_main_menu, get_role_keyboard, get_teacher_menu, get_student_menu, get_schoolboy_menu
from app.database.database import db
from app.database.models import User
from app.database.models import User, teacher_student_association
from app.handlers.workload import *

router = Router()
logger = logging.getLogger(__name__)


class UserRegistration(StatesGroup):
    waiting_for_grade = State()


class RoleSelection(StatesGroup):
    waiting_for_role = State()
    waiting_for_class_name = State()
    waiting_for_group_name = State()


class TeacherActions(StatesGroup):
    waiting_for_student_id = State()
    waiting_for_student_remove_id = State()


@router.message(Command("start"))
async def cmd_start(message: types.Message, state: FSMContext):
    """Начало работы с ботом - выбор роли"""
    await state.clear()

    async with db.async_session() as session:
        from sqlalchemy import select

        # Проверяем, есть ли уже пользователь
        result = await session.execute(
            select(User).where(User.telegram_id == message.from_user.id)
        )
        user = result.scalar_one_or_none()

        if user and user.role:
            # Пользователь уже выбрал роль - показываем соответствующее меню
            await show_role_specific_menu(message, user.role)
            return

        # Новый пользователь - предлагаем выбрать роль
        await message.answer(
            "👋 <b>Добро пожаловать в School Prime!</b>\n\n"
            "📚 <b>Пожалуйста, выберите вашу роль:</b>",
            parse_mode="HTML",
            reply_markup=get_role_keyboard()
        )
        await state.set_state(RoleSelection.waiting_for_role)


@router.message(RoleSelection.waiting_for_role)
async def process_role_selection(message: types.Message, state: FSMContext):
    """Обработка выбора роли"""
    role = message.text

    if role == "👨‍🎓 Школьник":
        await message.answer(
            "🏫 <b>Отлично! Вы школьник.</b>\n\n"
            "📝 Введите ваш класс (например: 10А, 11Б):",
            parse_mode="HTML",
            reply_markup=types.ReplyKeyboardRemove()
        )
        await state.set_state(RoleSelection.waiting_for_class_name)
        await state.update_data(role="schoolboy")

    elif role == "🎓 Студент":
        await message.answer(
            "🎓 <b>Отлично! Вы студент.</b>\n\n"
            "📝 Введите название вашей группы (например: ИС-21, ПМИ-31):",
            parse_mode="HTML",
            reply_markup=types.ReplyKeyboardRemove()
        )
        await state.set_state(RoleSelection.waiting_for_group_name)
        await state.update_data(role="student")

    elif role == "👨‍🏫 Учитель":
        # Сразу сохраняем учителя
        await save_user_with_role(message, "teacher", "")
        await message.answer(
            "👨‍🏫 <b>Отлично! Вы учитель.</b>\n\n"
            "Теперь у вас есть доступ к управлению учениками и расписанием!",
            parse_mode="HTML",
            reply_markup=get_teacher_menu()
        )
        await state.clear()

    else:
        await message.answer(
            "❌ Пожалуйста, выберите роль из предложенных вариантов:",
            reply_markup=get_role_keyboard()
        )


@router.message(RoleSelection.waiting_for_class_name)
async def process_class_name(message: types.Message, state: FSMContext):
    """Обработка ввода названия класса"""
    class_name = message.text.strip()
    data = await state.get_data()

    await save_user_with_role(message, data['role'], class_name)
    await message.answer(
        f"🏫 <b>Отлично! Вы школьник класса {class_name}.</b>\n\n"
        f"Ваш ID: <code>{message.from_user.id}</code>\n\n"
        f"🔑 <b>Сообщите этот ID учителю, чтобы он добавил вас в класс</b>",
        parse_mode="HTML",
        reply_markup=get_schoolboy_menu()
    )
    await state.clear()


@router.message(RoleSelection.waiting_for_group_name)
async def process_group_name(message: types.Message, state: FSMContext):
    """Обработка ввода названия группы"""
    group_name = message.text.strip()
    data = await state.get_data()

    await save_user_with_role(message, data['role'], group_name)
    await message.answer(
        f"🎓 <b>Отлично! Вы студент группы {group_name}.</b>\n\n"
        f"Ваш ID: <code>{message.from_user.id}</code>\n\n"
        f"🔑 <b>Сообщите этот ID преподавателю, чтобы он добавил вас в группу</b>",
        parse_mode="HTML",
        reply_markup=get_student_menu()
    )
    await state.clear()


# async def save_user_with_role(message: types.Message, role: str, class_or_group: str):
#     """Сохранение пользователя с выбранной ролью"""
#     async with db.async_session() as session:
#         from sqlalchemy import select
#
#         # Проверяем, есть ли уже пользователь
#         result = await session.execute(
#             select(User).where(User.telegram_id == message.from_user.id)
#         )
#         user = result.scalar_one_or_none()
#
#         if user:
#             # Обновляем существующего пользователя
#             user.role = role
#             if role == "schoolboy":
#                 user.class_name = class_or_group
#                 user.grade = class_or_group  # Сохраняем также в grade для совместимости
#             elif role == "student":
#                 user.group_name = class_or_group
#             user.user_type = "student" if role in ["schoolboy", "student"] else "teacher"
#         else:
#             # Создаем нового пользователя
#             user = User(
#                 telegram_id=message.from_user.id,
#                 username=message.from_user.username,
#                 first_name=message.from_user.first_name,
#                 last_name=message.from_user.last_name,
#                 user_type="student" if role in ["schoolboy", "student"] else "teacher",
#                 role=role,
#                 class_name=class_or_group if role == "schoolboy" else None,
#                 group_name=class_or_group if role == "student" else None,
#                 grade=class_or_group if role == "schoolboy" else None
#             )
#             session.add(user)
#
#         await session.commit()
async def save_user_with_role(message: types.Message, role: str, class_or_group: str):
    """Сохранение пользователя с выбранной ролью"""
    async with db.async_session() as session:
        from sqlalchemy import select

        # Проверяем, есть ли уже пользователь
        result = await session.execute(
            select(User).where(User.telegram_id == message.from_user.id)
        )
        user = result.scalar_one_or_none()

        if user:
            # Обновляем существующего пользователя
            user.role = role
            user.user_type = "teacher" if role == "teacher" else "student"

            if role == "schoolboy":
                user.class_name = class_or_group
                user.grade = class_or_group
            elif role == "student":
                user.group_name = class_or_group
            elif role == "teacher":
                user.user_type = "teacher"
        else:
            # Создаем нового пользователя
            user = User(
                telegram_id=message.from_user.id,
                username=message.from_user.username,
                first_name=message.from_user.first_name,
                last_name=message.from_user.last_name,
                user_type="teacher" if role == "teacher" else "student",
                role=role,
                class_name=class_or_group if role == "schoolboy" else None,
                group_name=class_or_group if role == "student" else None,
                grade=class_or_group if role == "schoolboy" else None
            )
            session.add(user)

        await session.commit()
        return user


async def show_role_specific_menu(message: types.Message, role: str):
    """Показ меню в зависимости от роли"""
    if role == "schoolboy":
        await message.answer(
            "🏫 <b>Меню школьника</b>",
            parse_mode="HTML",
            reply_markup=get_schoolboy_menu()
        )
    elif role == "student":
        await message.answer(
            "🎓 <b>Меню студента</b>",
            parse_mode="HTML",
            reply_markup=get_student_menu()
        )
    elif role == "teacher":
        await message.answer(
            "👨‍🏫 <b>Меню учителя</b>",
            parse_mode="HTML",
            reply_markup=get_teacher_menu()
        )
    else:
        # Если роль не распознана, предлагаем выбрать заново
        await message.answer(
            "👋 <b>Давайте выберем вашу роль:</b>",
            parse_mode="HTML",
            reply_markup=get_role_keyboard()
        )


# ===== НОВЫЕ ФУНКЦИИ ДЛЯ УЧИТЕЛЯ =====

@router.message(F.text == "👥 Мои ученики")
async def show_my_students(message: types.Message):
    """Показать список учеников учителя"""
    async with db.async_session() as session:
        from sqlalchemy import select

        # Получаем текущего учителя
        teacher_result = await session.execute(
            select(User).where(User.telegram_id == message.from_user.id)
        )
        teacher = teacher_result.scalar_one_or_none()

        if not teacher:
            await message.answer("❌ Учитель не найден")
            return

        # Получаем учеников через прямой запрос к ассоциативной таблице
        students_result = await session.execute(
            select(User).join(
                teacher_student_association,
                User.id == teacher_student_association.c.student_id
            ).where(
                teacher_student_association.c.teacher_id == teacher.id
            )
        )
        students = students_result.scalars().all()

        if not students:
            keyboard = types.InlineKeyboardMarkup(
                inline_keyboard=[
                    [types.InlineKeyboardButton(text="➕ Добавить ученика", callback_data="add_student")],
                    [types.InlineKeyboardButton(text="🔄 Обновить", callback_data="refresh_students")]
                ]
            )
            await message.answer(
                "👥 <b>Ваши ученики</b>\n\n"
                "❌ У вас пока нет учеников.\n\n"
                "Чтобы добавить ученика:\n"
                "1. Попросите ученика написать /start и выбрать роль 'Школьник'\n"
                "2. Попросите его отправить вам свой ID командой '🆔 Мой ID'\n"
                "3. Добавьте ученика по ID",
                parse_mode="HTML",
                reply_markup=keyboard
            )
        else:
            students_list = "\n".join([
                f"• {student.first_name} (ID: <code>{student.telegram_id}</code>) - {student.class_name or 'Без класса'}"
                for student in students
            ])

            keyboard = types.InlineKeyboardMarkup(
                inline_keyboard=[
                    [types.InlineKeyboardButton(text="➕ Добавить ученика", callback_data="add_student")],
                    [types.InlineKeyboardButton(text="🗑 Удалить ученика", callback_data="remove_student")],
                    [types.InlineKeyboardButton(text="🔄 Обновить", callback_data="refresh_students")]
                ]
            )

            await message.answer(
                f"👥 <b>Ваши ученики</b>\n\n"
                f"📊 Всего учеников: {len(students)}\n\n"
                f"{students_list}",
                parse_mode="HTML",
                reply_markup=keyboard
            )

    @router.message(F.text == "➕ Добавить ученика")
    async def add_student_command(message: types.Message, state: FSMContext):
        """Добавление ученика по ID"""
        await message.answer(
            "👤 <b>Добавление ученика</b>\n\n"
            "📝 Введите ID ученика:\n\n"
            "<i>Ученик может получить свой ID командой '🆔 Мой ID'</i>",
            parse_mode="HTML",
            reply_markup=types.ReplyKeyboardRemove()
        )
        await state.set_state(TeacherActions.waiting_for_student_id)

    @router.message(TeacherActions.waiting_for_student_id)
    async def process_student_id(message: types.Message, state: FSMContext):
        """Обработка ID ученика"""
        try:
            student_id = int(message.text.strip())
        except ValueError:
            await message.answer(
                "❌ <b>Неверный формат ID!</b>\n\n"
                "ID должен быть числом. Попробуйте еще раз:",
                parse_mode="HTML"
            )
            return

        # Проверяем, не пытаемся ли добавить себя
        if student_id == message.from_user.id:
            await message.answer(
                "❌ <b>Нельзя добавить самого себя!</b>\n\n"
                "Введите ID ученика:",
                parse_mode="HTML",
                reply_markup=get_teacher_menu()
            )
            await state.clear()
            return

        async with db.async_session() as session:
            from sqlalchemy import select, insert

            # Получаем текущего учителя
            teacher_result = await session.execute(
                select(User).where(User.telegram_id == message.from_user.id)
            )
            teacher = teacher_result.scalar_one_or_none()

            if not teacher:
                await message.answer("❌ Учитель не найден")
                await state.clear()
                return

            # Проверяем существование ученика
            student_result = await session.execute(
                select(User).where(User.telegram_id == student_id)
            )
            student = student_result.scalar_one_or_none()

            if not student:
                await message.answer(
                    "❌ <b>Ученик не найден!</b>\n\n"
                    "Убедитесь, что:\n"
                    "• Ученик запустил бота командой /start\n"
                    "• ID введен правильно\n"
                    "• Ученик выбрал роль 'Школьник'\n\n"
                    "Попробуйте другой ID:",
                    parse_mode="HTML",
                    reply_markup=get_teacher_menu()
                )
                await state.clear()
                return

            if student.role != "schoolboy":
                await message.answer(
                    "❌ <b>Этот пользователь не школьник!</b>\n\n"
                    "Можно добавлять только пользователей с ролью 'Школьник'\n\n"
                    "Попробуйте другой ID:",
                    parse_mode="HTML",
                    reply_markup=get_teacher_menu()
                )
                await state.clear()
                return

            # Проверяем, не добавлен ли уже этот ученик
            existing_result = await session.execute(
                select(teacher_student_association).where(
                    teacher_student_association.c.teacher_id == teacher.id,
                    teacher_student_association.c.student_id == student.id
                )
            )
            existing = existing_result.scalar_one_or_none()

            if existing:
                await message.answer(
                    "❌ <b>Этот ученик уже у вас в списке!</b>\n\n"
                    "Попробуйте другой ID:",
                    parse_mode="HTML",
                    reply_markup=get_teacher_menu()
                )
                await state.clear()
                return

            # Добавляем связь в ассоциативную таблицу
            try:
                await session.execute(
                    insert(teacher_student_association).values(
                        teacher_id=teacher.id,
                        student_id=student.id
                    )
                )
                await session.commit()

                await message.answer(
                    f"✅ <b>Ученик успешно добавлен!</b>\n\n"
                    f"👤 <b>Имя:</b> {student.first_name}\n"
                    f"🏫 <b>Класс:</b> {student.class_name or 'Не указан'}\n"
                    f"🆔 <b>ID:</b> <code>{student.telegram_id}</code>",
                    parse_mode="HTML",
                    reply_markup=get_teacher_menu()
                )

                # Уведомляем ученика
                try:
                    await message.bot.send_message(
                        student_id,
                        f"✅ <b>Вас добавил учитель!</b>\n\n"
                        f"👨‍🏫 Теперь вы в классе у учителя {teacher.first_name}",
                        parse_mode="HTML"
                    )
                except Exception as e:
                    logger.error(f"Не удалось уведомить ученика: {e}")

            except Exception as e:
                logger.error(f"Ошибка при добавлении ученика: {e}")
                await message.answer(
                    "❌ <b>Ошибка при добавлении ученика!</b>\n\n"
                    "Попробуйте позже или обратитесь к администратору.",
                    parse_mode="HTML",
                    reply_markup=get_teacher_menu()
                )

        await state.clear()

    @router.message(F.text == "🗑 Удалить ученика")
    async def remove_student_command(message: types.Message, state: FSMContext):
        """Удаление ученика"""
        async with db.async_session() as session:
            from sqlalchemy import select

            # Получаем текущего учителя
            teacher_result = await session.execute(
                select(User).where(User.telegram_id == message.from_user.id)
            )
            teacher = teacher_result.scalar_one_or_none()

            if not teacher:
                await message.answer("❌ Учитель не найден")
                return

            # Получаем учеников учителя
            students_result = await session.execute(
                select(User).join(
                    teacher_student_association,
                    User.id == teacher_student_association.c.student_id
                ).where(
                    teacher_student_association.c.teacher_id == teacher.id
                )
            )
            students = students_result.scalars().all()

            if not students:
                await message.answer(
                    "❌ У вас нет учеников для удаления",
                    reply_markup=get_teacher_menu()
                )
                return

            students_list = "\n".join([
                f"• {student.first_name} (ID: <code>{student.telegram_id}</code>)"
                for student in students
            ])

            await message.answer(
                f"🗑 <b>Удаление ученика</b>\n\n"
                f"Ваши ученики:\n{students_list}\n\n"
                "Введите ID ученика для удаления:",
                parse_mode="HTML"
            )
            await state.set_state(TeacherActions.waiting_for_student_remove_id)

    @router.message(TeacherActions.waiting_for_student_remove_id)
    async def process_student_remove(message: types.Message, state: FSMContext):
        """Обработка удаления ученика"""
        try:
            student_id = int(message.text.strip())
        except ValueError:
            await message.answer(
                "❌ Неверный формат ID! Введите число:",
                parse_mode="HTML"
            )
            return

        async with db.async_session() as session:
            from sqlalchemy import select, delete

            # Получаем текущего учителя
            teacher_result = await session.execute(
                select(User).where(User.telegram_id == message.from_user.id)
            )
            teacher = teacher_result.scalar_one_or_none()

            if not teacher:
                await message.answer("❌ Учитель не найден")
                await state.clear()
                return

            # Находим ученика по telegram_id
            student_result = await session.execute(
                select(User).where(User.telegram_id == student_id)
            )
            student = student_result.scalar_one_or_none()

            if not student:
                await message.answer(
                    "❌ Ученик с таким ID не найден!",
                    reply_markup=get_teacher_menu()
                )
                await state.clear()
                return

            # Проверяем, что ученик действительно у этого учителя
            existing_result = await session.execute(
                select(teacher_student_association).where(
                    teacher_student_association.c.teacher_id == teacher.id,
                    teacher_student_association.c.student_id == student.id
                )
            )
            existing = existing_result.scalar_one_or_none()

            if not existing:
                await message.answer(
                    "❌ Этот ученик не находится в вашем классе!",
                    reply_markup=get_teacher_menu()
                )
                await state.clear()
                return

            # Удаляем связь из ассоциативной таблицы
            try:
                await session.execute(
                    delete(teacher_student_association).where(
                        teacher_student_association.c.teacher_id == teacher.id,
                        teacher_student_association.c.student_id == student.id
                    )
                )
                await session.commit()

                await message.answer(
                    f"✅ Ученик {student.first_name} удален из вашего класса!",
                    reply_markup=get_teacher_menu()
                )

                # Уведомляем ученика
                try:
                    await message.bot.send_message(
                        student_id,
                        f"❌ <b>Вас удалили из класса</b>\n\n"
                        f"👨‍🏫 Учитель {teacher.first_name} удалил вас из своего класса",
                        parse_mode="HTML"
                    )
                except Exception as e:
                    logger.error(f"Не удалось уведомить ученика: {e}")

            except Exception as e:
                logger.error(f"Ошибка при удалении ученика: {e}")
                await message.answer(
                    "❌ <b>Ошибка при удалении ученика!</b>\n\n"
                    "Попробуйте позже или обратитесь к администратору.",
                    parse_mode="HTML",
                    reply_markup=get_teacher_menu()
                )

        await state.clear()


@router.message(F.text == "🗑 Удалить ученика")
async def remove_student_command(message: types.Message, state: FSMContext):
    """Удаление ученика"""
    async with db.async_session() as session:
        from sqlalchemy import select

        # Получаем текущего учителя
        teacher_result = await session.execute(
            select(User).where(User.telegram_id == message.from_user.id)
        )
        teacher = teacher_result.scalar_one_or_none()

        if not teacher:
            await message.answer("❌ Учитель не найден")
            return

        students = teacher.students

        if not students:
            await message.answer(
                "❌ У вас нет учеников для удаления",
                reply_markup=get_teacher_menu()
            )
            return

        students_list = "\n".join([
            f"• {student.first_name} (ID: <code>{student.telegram_id}</code>)"
            for student in students
        ])

        await message.answer(
            f"🗑 <b>Удаление ученика</b>\n\n"
            f"Ваши ученики:\n{students_list}\n\n"
            "Введите ID ученика для удаления:",
            parse_mode="HTML"
        )
        await state.set_state(TeacherActions.waiting_for_student_remove_id)


@router.message(TeacherActions.waiting_for_student_remove_id)
async def process_student_remove(message: types.Message, state: FSMContext):
    """Обработка удаления ученика"""
    try:
        student_id = int(message.text.strip())
    except ValueError:
        await message.answer(
            "❌ Неверный формат ID! Введите число:",
            parse_mode="HTML"
        )
        return

    async with db.async_session() as session:
        from sqlalchemy import select

        # Получаем текущего учителя
        teacher_result = await session.execute(
            select(User).where(User.telegram_id == message.from_user.id)
        )
        teacher = teacher_result.scalar_one_or_none()

        if not teacher:
            await message.answer("❌ Учитель не найден")
            await state.clear()
            return

        # Находим ученика среди учеников учителя
        student_to_remove = None
        for student in teacher.students:
            if student.telegram_id == student_id:
                student_to_remove = student
                break

        if not student_to_remove:
            await message.answer(
                "❌ Ученик с таким ID не найден среди ваших учеников!",
                reply_markup=get_teacher_menu()
            )
            await state.clear()
            return

        # Удаляем связь
        teacher.students.remove(student_to_remove)
        await session.commit()

        await message.answer(
            f"✅ Ученик {student_to_remove.first_name} удален из вашего класса!",
            reply_markup=get_teacher_menu()
        )

        # Уведомляем ученика
        try:
            await message.bot.send_message(
                student_id,
                f"❌ <b>Вас удалили из класса</b>\n\n"
                f"👨‍🏫 Учитель {teacher.first_name} удалил вас из своего класса",
                parse_mode="HTML"
            )
        except Exception as e:
            logger.error(f"Не удалось уведомить ученика: {e}")

    await state.clear()


# Обработчики для inline кнопок
@router.callback_query(F.data == "refresh_students")
async def refresh_students(callback: types.CallbackQuery):
    """Обновить список учеников"""
    await callback.message.delete()
    await show_my_students(callback.message)


@router.callback_query(F.data == "add_student")
async def add_student_callback(callback: types.CallbackQuery, state: FSMContext):
    """Добавить ученика через inline кнопку"""
    await callback.message.delete()
    await add_student_command(callback.message, state)


@router.callback_query(F.data == "remove_student")
async def remove_student_callback(callback: types.CallbackQuery, state: FSMContext):
    """Удалить ученика через inline кнопку"""
    await callback.message.delete()
    await remove_student_command(callback.message, state)


@router.message(F.text == "🆔 Мой ID")
async def show_my_id(message: types.Message):
    """Показ ID пользователя"""
    await message.answer(
        f"🔑 <b>Ваш ID:</b> <code>{message.from_user.id}</code>\n\n"
        f"📋 <b>Сообщите этот ID учителю/преподавателю</b>",
        parse_mode="HTML"
    )


# Старые функции для обратной совместимости
async def ask_grade(message: types.Message, state: FSMContext):
    """Спрашиваем класс ученика (для обратной совместимости)"""
    keyboard = types.ReplyKeyboardMarkup(
        keyboard=[
            [types.KeyboardButton(text="1 класс"), types.KeyboardButton(text="2 класс"),
             types.KeyboardButton(text="3 класс")],
            [types.KeyboardButton(text="4 класс"), types.KeyboardButton(text="5 класс"),
             types.KeyboardButton(text="6 класс")],
            [types.KeyboardButton(text="7 класс"), types.KeyboardButton(text="8 класс"),
             types.KeyboardButton(text="9 класс")],
            [types.KeyboardButton(text="10 класс"), types.KeyboardButton(text="11 класс"),
             types.KeyboardButton(text="2 курс")],
            [types.KeyboardButton(text="3 курс"), types.KeyboardButton(text="4 курс")]
        ],
        resize_keyboard=True
    )

    await message.answer(
        "Выбери свой класс или курс:",
        reply_markup=keyboard
    )
    await state.set_state(UserRegistration.waiting_for_grade)


@router.message(UserRegistration.waiting_for_grade)
async def process_grade(message: types.Message, state: FSMContext):
    """Обрабатываем выбор класса (для обратной совместимости)"""
    valid_grades = ["5 класс", "6 класс", "7 класс", "8 класс", "9 класс", "10 класс", "11 класс",
                    "1 курс", "2 курс", "3 курс", "4 курс"]

    if message.text not in valid_grades:
        await message.answer("❌ Пожалуйста, выбери класс из списка")
        return

    async with db.async_session() as session:
        # Создаем пользователя
        user = User(
            telegram_id=message.from_user.id,
            username=message.from_user.username or "Не указан",
            first_name=message.from_user.first_name or "Не указано",
            last_name=message.from_user.last_name or "Не указано",
            user_type="student",
            grade=message.text,
            role="schoolboy",
            class_name=message.text
        )

        session.add(user)
        await session.commit()

    await message.answer(
        f"✅ Отлично! Ты в {message.text}!\n\n"
        f"👋 Приятно познакомиться, {message.from_user.first_name}!\n\n"
        "Теперь давай настроим твое расписание, чтобы я мог:\n"
        "• 📍 Подсказывать, куда идти на следующий урок\n"
        "• 🕒 Напоминать о начале занятий\n"
        "• ⚖️ Следить за твоей нагрузкой\n"
        "• 🔄 Сообщать о заменах\n\n"
        "Используй кнопки ниже для навигации:",
        reply_markup=get_main_menu()
    )
    await state.clear()


@router.message(F.text.in_(["👥 Управление классом", "👥 Мои ученики"]))
async def show_my_students(message: types.Message):
    """Показать список учеников учителя"""
    async with db.async_session() as session:
        from sqlalchemy import select

        # Получаем текущего учителя
        teacher_result = await session.execute(
            select(User).where(User.telegram_id == message.from_user.id)
        )
        teacher = teacher_result.scalar_one_or_none()

        if not teacher:
            await message.answer("❌ Учитель не найден")
            return

        # Загружаем учеников через отдельный запрос
        students_result = await session.execute(
            select(User).join(
                teacher_student_association,
                User.id == teacher_student_association.c.student_id
            ).where(
                teacher_student_association.c.teacher_id == teacher.id
            )
        )
        students = students_result.scalars().all()

        if not students:
            keyboard = types.InlineKeyboardMarkup(
                inline_keyboard=[
                    [types.InlineKeyboardButton(text="➕ Добавить ученика", callback_data="add_student")],
                    [types.InlineKeyboardButton(text="🔄 Обновить", callback_data="refresh_students")]
                ]
            )
            await message.answer(
                "👥 <b>Ваши ученики</b>\n\n"
                "❌ У вас пока нет учеников.\n\n"
                "Чтобы добавить ученика:\n"
                "1. Попросите ученика написать /start и выбрать роль 'Школьник'\n"
                "2. Попросите его отправить вам свой ID командой '🆔 Мой ID'\n"
                "3. Добавьте ученика по ID",
                parse_mode="HTML",
                reply_markup=keyboard
            )
        else:
            students_list = "\n".join([
                f"• {student.first_name} (ID: <code>{student.telegram_id}</code>) - {student.class_name or 'Без класса'}"
                for student in students
            ])

            keyboard = types.InlineKeyboardMarkup(
                inline_keyboard=[
                    [types.InlineKeyboardButton(text="➕ Добавить ученика", callback_data="add_student")],
                    [types.InlineKeyboardButton(text="🗑 Удалить ученика", callback_data="remove_student")],
                    [types.InlineKeyboardButton(text="🔄 Обновить", callback_data="refresh_students")]
                ]
            )

            await message.answer(
                f"👥 <b>Ваши ученики</b>\n\n"
                f"📊 Всего учеников: {len(students)}\n\n"
                f"{students_list}",
                parse_mode="HTML",
                reply_markup=keyboard
            )


@router.message(F.text == "➕ Добавить ученика")
async def add_student_command(message: types.Message, state: FSMContext):
    """Добавление ученика по ID"""
    await message.answer(
        "👤 <b>Добавление ученика</b>\n\n"
        "📝 Введите ID ученика:\n\n"
        "<i>Ученик может получить свой ID командой '🆔 Мой ID'</i>",
        parse_mode="HTML",
        reply_markup=types.ReplyKeyboardRemove()
    )
    await state.set_state(TeacherActions.waiting_for_student_id)


@router.message(TeacherActions.waiting_for_student_id)
async def process_student_id(message: types.Message, state: FSMContext):
    """Обработка ID ученика"""
    try:
        student_id = int(message.text.strip())
    except ValueError:
        await message.answer(
            "❌ <b>Неверный формат ID!</b>\n\n"
            "ID должен быть числом. Попробуйте еще раз:",
            parse_mode="HTML"
        )
        return

    # Проверяем, не пытаемся ли добавить себя
    if student_id == message.from_user.id:
        await message.answer(
            "❌ <b>Нельзя добавить самого себя!</b>\n\n"
            "Введите ID ученика:",
            parse_mode="HTML"
        )
        return

    async with db.async_session() as session:
        from sqlalchemy import select, insert

        # Получаем текущего учителя
        teacher_result = await session.execute(
            select(User).where(User.telegram_id == message.from_user.id)
        )
        teacher = teacher_result.scalar_one_or_none()

        if not teacher:
            await message.answer("❌ Учитель не найден")
            await state.clear()
            return

        # Проверяем существование ученика
        student_result = await session.execute(
            select(User).where(User.telegram_id == student_id)
        )
        student = student_result.scalar_one_or_none()

        if not student:
            await message.answer(
                "❌ <b>Ученик не найден!</b>\n\n"
                "Убедитесь, что:\n"
                "• Ученик запустил бота командой /start\n"
                "• ID введен правильно\n"
                "• Ученик выбрал роль 'Школьник'\n\n"
                "Попробуйте еще раз:",
                parse_mode="HTML"
            )
            return

        if student.role != "schoolboy":
            await message.answer(
                "❌ <b>Этот пользователь не школьник!</b>\n\n"
                "Можно добавлять только пользователей с ролью 'Школьник'\n\n"
                "Попробуйте другой ID:",
                parse_mode="HTML"
            )
            return

        # Проверяем, не добавлен ли уже этот ученик
        existing_result = await session.execute(
            select(teacher_student_association).where(
                teacher_student_association.c.teacher_id == teacher.id,
                teacher_student_association.c.student_id == student.id
            )
        )
        existing = existing_result.scalar_one_or_none()

        if existing:
            await message.answer(
                "❌ <b>Этот ученик уже у вас в списке!</b>\n\n"
                "Попробуйте другой ID:",
                parse_mode="HTML",
                reply_markup=get_teacher_menu()
            )
            await state.clear()
            return

        # Добавляем связь в ассоциативную таблицу
        await session.execute(
            insert(teacher_student_association).values(
                teacher_id=teacher.id,
                student_id=student.id
            )
        )
        await session.commit()

        await message.answer(
            f"✅ <b>Ученик успешно добавлен!</b>\n\n"
            f"👤 <b>Имя:</b> {student.first_name}\n"
            f"🏫 <b>Класс:</b> {student.class_name or 'Не указан'}\n"
            f"🆔 <b>ID:</b> <code>{student.telegram_id}</code>",
            parse_mode="HTML",
            reply_markup=get_teacher_menu()
        )

        # Уведомляем ученика
        try:
            await message.bot.send_message(
                student_id,
                f"✅ <b>Вас добавил учитель!</b>\n\n"
                f"👨‍🏫 Теперь вы в классе у учителя {teacher.first_name}",
                parse_mode="HTML"
            )
        except Exception as e:
            logger.error(f"Не удалось уведомить ученика: {e}")

    await state.clear()


@router.message(F.text == "🗑 Удалить ученика")
async def remove_student_command(message: types.Message, state: FSMContext):
    """Удаление ученика"""
    async with db.async_session() as session:
        from sqlalchemy import select

        # Получаем текущего учителя
        teacher_result = await session.execute(
            select(User).where(User.telegram_id == message.from_user.id)
        )
        teacher = teacher_result.scalar_one_or_none()

        if not teacher:
            await message.answer("❌ Учитель не найден")
            return

        # Получаем учеников учителя
        students_result = await session.execute(
            select(User).join(
                teacher_student_association,
                User.id == teacher_student_association.c.student_id
            ).where(
                teacher_student_association.c.teacher_id == teacher.id
            )
        )
        students = students_result.scalars().all()

        if not students:
            await message.answer(
                "❌ У вас нет учеников для удаления",
                reply_markup=get_teacher_menu()
            )
            return

        students_list = "\n".join([
            f"• {student.first_name} (ID: <code>{student.telegram_id}</code>)"
            for student in students
        ])

        await message.answer(
            f"🗑 <b>Удаление ученика</b>\n\n"
            f"Ваши ученики:\n{students_list}\n\n"
            "Введите ID ученика для удаления:",
            parse_mode="HTML"
        )
        await state.set_state(TeacherActions.waiting_for_student_remove_id)


@router.message(TeacherActions.waiting_for_student_remove_id)
async def process_student_remove(message: types.Message, state: FSMContext):
    """Обработка удаления ученика"""
    try:
        student_id = int(message.text.strip())
    except ValueError:
        await message.answer(
            "❌ Неверный формат ID! Введите число:",
            parse_mode="HTML"
        )
        return

    async with db.async_session() as session:
        from sqlalchemy import select, delete

        # Получаем текущего учителя
        teacher_result = await session.execute(
            select(User).where(User.telegram_id == message.from_user.id)
        )
        teacher = teacher_result.scalar_one_or_none()

        if not teacher:
            await message.answer("❌ Учитель не найден")
            await state.clear()
            return

        # Находим ученика по telegram_id
        student_result = await session.execute(
            select(User).where(User.telegram_id == student_id)
        )
        student = student_result.scalar_one_or_none()

        if not student:
            await message.answer(
                "❌ Ученик с таким ID не найден!",
                reply_markup=get_teacher_menu()
            )
            await state.clear()
            return

        # Проверяем, что ученик действительно у этого учителя
        existing_result = await session.execute(
            select(teacher_student_association).where(
                teacher_student_association.c.teacher_id == teacher.id,
                teacher_student_association.c.student_id == student.id
            )
        )
        existing = existing_result.scalar_one_or_none()

        if not existing:
            await message.answer(
                "❌ Этот ученик не находится в вашем классе!",
                reply_markup=get_teacher_menu()
            )
            await state.clear()
            return

        # Удаляем связь из ассоциативной таблицы
        await session.execute(
            delete(teacher_student_association).where(
                teacher_student_association.c.teacher_id == teacher.id,
                teacher_student_association.c.student_id == student.id
            )
        )
        await session.commit()

        await message.answer(
            f"✅ Ученик {student.first_name} удален из вашего класса!",
            reply_markup=get_teacher_menu()
        )

        # Уведомляем ученика
        try:
            await message.bot.send_message(
                student_id,
                f"❌ <b>Вас удалили из класса</b>\n\n"
                f"👨‍🏫 Учитель {teacher.first_name} удалил вас из своего класса",
                parse_mode="HTML"
            )
        except Exception as e:
            logger.error(f"Не удалось уведомить ученика: {e}")

    await state.clear()

# # Или универсальный вариант (работает для обоих текстов)
# @router.message(F.text.in_(["👥 Управление классом", "👥 Мои ученики"]))
# async def manage_class_universal(message: types.Message):
#     """Управление классом - показывает список учеников"""
#     await show_my_students(message)

@router.message(F.text == "⚙️ Настройки")
async def settings_menu(message: types.Message):
    """Настройки профиля"""
    async with db.async_session() as session:
        from sqlalchemy import select

        result = await session.execute(
            select(User).where(User.telegram_id == message.from_user.id)
        )
        user = result.scalar_one_or_none()

    if user:
        keyboard = types.ReplyKeyboardMarkup(
            keyboard=[
                [types.KeyboardButton(text="✏️ Изменить класс")],
                [types.KeyboardButton(text="🔔 Уведомления"), types.KeyboardButton(text="🔄 Сбросить данные")],
                [types.KeyboardButton(text="🔙 Главное меню")]
            ],
            resize_keyboard=True
        )

        await message.answer(
            f"⚙️ <b>Настройки профиля</b>\n\n"
            f"👤 <b>Имя:</b> {user.first_name}\n"
            f"🎓 <b>Класс:</b> {user.grade or 'Не указан'}\n"
            f"📅 <b>Зарегистрирован:</b> {user.created_at.strftime('%d.%m.%Y')}\n\n"
            "Что хочешь изменить?",
            parse_mode="HTML",
            reply_markup=keyboard
        )
    else:
        await message.answer("❌ Сначала зарегистрируйся с помощью /start")


@router.message(F.text == "🔙 Главное меню")
async def back_to_main_menu(message: types.Message):
    """Возврат в главное меню"""
    await message.answer("🏠 Главное меню:", reply_markup=get_main_menu())