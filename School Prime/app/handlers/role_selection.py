import logging
from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from app.database.database import db
from app.database.models import User
from app.keyboards.main_menu import get_role_keyboard, get_teacher_menu, get_student_menu, get_schoolboy_menu

router = Router()
logger = logging.getLogger(__name__)


class RoleSelection(StatesGroup):
    waiting_for_role = State()
    waiting_for_class_name = State()
    waiting_for_group_name = State()


@router.message(Command("start"))
async def start_command(message: types.Message, state: FSMContext):
    """Обработка команды /start с выбором роли"""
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
            "Теперь у вас есть доступ к управлению расписанием класса!",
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
            if role == "schoolboy":
                user.class_name = class_or_group
            elif role == "student":
                user.group_name = class_or_group
        else:
            # Создаем нового пользователя
            user = User(
                telegram_id=message.from_user.id,
                username=message.from_user.username,
                first_name=message.from_user.first_name,
                last_name=message.from_user.last_name,
                user_type="student" if role in ["schoolboy", "student"] else "teacher",
                role=role,
                class_name=class_or_group if role == "schoolboy" else None,
                group_name=class_or_group if role == "student" else None
            )
            session.add(user)

        await session.commit()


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


@router.message(F.text == "🆔 Мой ID")
async def show_my_id(message: types.Message):
    """Показ ID пользователя"""
    await message.answer(
        f"🔑 <b>Ваш ID:</b> <code>{message.from_user.id}</code>\n\n"
        f"📋 <b>Сообщите этот ID учителю/преподавателю</b>",
        parse_mode="HTML"
    )