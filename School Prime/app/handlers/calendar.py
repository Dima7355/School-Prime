from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from datetime import datetime, timedelta

from app.database.database import db
from app.database.models import CalendarEvent, User

router = Router()


class EventCreation(StatesGroup):
    waiting_for_title = State()
    waiting_for_description = State()
    waiting_for_date = State()
    waiting_for_type = State()


@router.message(F.text == "🗓️ Календарь событий")
@router.message(Command("calendar"))
async def calendar_menu(message: types.Message):
    """Меню календаря"""
    keyboard = types.InlineKeyboardMarkup(
        inline_keyboard=[
            [types.InlineKeyboardButton(text="📝 Добавить событие", callback_data="add_event")],
            [types.InlineKeyboardButton(text="👁️ Посмотреть события", callback_data="view_events")],
            [types.InlineKeyboardButton(text="📅 События на неделю", callback_data="week_events")]
        ]
    )

    await message.answer(
        "🗓️ Календарь событий\n\n"
        "Здесь вы можете управлять:\n"
        "• 📝 Домашними заданиями\n"
        "• 🎯 Контрольными работами\n"
        "• 📚 Проектами\n"
        "• 🎉 Школьными событиями\n"
        "• 🏖️ Каникулами",
        reply_markup=keyboard
    )


@router.callback_query(F.data == "add_event")
async def start_event_creation(callback: types.CallbackQuery, state: FSMContext):
    """Начало создания события"""
    await callback.message.answer(
        "Введите название события:",
        reply_markup=types.ReplyKeyboardRemove()
    )
    await state.set_state(EventCreation.waiting_for_title)
    await callback.answer()


@router.message(EventCreation.waiting_for_title)
async def process_event_title(message: types.Message, state: FSMContext):
    """Обрабатываем название события"""
    await state.update_data(title=message.text)

    type_keyboard = types.ReplyKeyboardMarkup(
        keyboard=[
            [types.KeyboardButton(text="📚 Домашнее задание")],
            [types.KeyboardButton(text="🎯 Контрольная работа")],
            [types.KeyboardButton(text="📝 Проект")],
            [types.KeyboardButton(text="🎉 Событие")],
            [types.KeyboardButton(text="🏖️ Каникулы")],
            [types.KeyboardButton(text="🔙 Отмена")]
        ],
        resize_keyboard=True
    )

    await message.answer("Выберите тип события:", reply_markup=type_keyboard)
    await state.set_state(EventCreation.waiting_for_type)


@router.message(EventCreation.waiting_for_type)
async def process_event_type(message: types.Message, state: FSMContext):
    """Обрабатываем тип события"""
    if message.text == "🔙 Отмена":
        await state.clear()
        await calendar_menu(message)
        return

    type_mapping = {
        "📚 Домашнее задание": "homework",
        "🎯 Контрольная работа": "test",
        "📝 Проект": "project",
        "🎉 Событие": "event",
        "🏖️ Каникулы": "holiday"
    }

    event_type = type_mapping.get(message.text, "event")
    await state.update_data(event_type=event_type)

    await message.answer(
        "Введите описание события:",
        reply_markup=types.ReplyKeyboardRemove()
    )
    await state.set_state(EventCreation.waiting_for_description)


@router.message(EventCreation.waiting_for_description)
async def process_event_description(message: types.Message, state: FSMContext):
    """Обрабатываем описание события"""
    await state.update_data(description=message.text)

    await message.answer(
        "Введите дату события в формате ДД.ММ.ГГГГ (например: 15.12.2023):"
    )
    await state.set_state(EventCreation.waiting_for_date)


@router.message(EventCreation.waiting_for_date)
async def process_event_date(message: types.Message, state: FSMContext):
    """Обрабатываем дату и сохраняем событие"""
    try:
        event_date = datetime.strptime(message.text, "%d.%m.%Y")

        data = await state.get_data()

        # Сохраняем в базу
        async with db.async_session() as session:
            user = await session.get(User, message.from_user.id)

            event = CalendarEvent(
                user_id=user.id,
                title=data['title'],
                description=data['description'],
                event_date=event_date,
                event_type=data['event_type']
            )
            session.add(event)
            await session.commit()

        type_emojis = {
            "homework": "📚",
            "test": "🎯",
            "project": "📝",
            "event": "🎉",
            "holiday": "🏖️"
        }

        emoji = type_emojis.get(data['event_type'], "📅")

        await message.answer(
            f"{emoji} Событие добавлено!\n\n"
            f"**Название:** {data['title']}\n"
            f"**Тип:** {data['event_type']}\n"
            f"**Дата:** {event_date.strftime('%d.%m.%Y')}\n"
            f"**Описание:** {data['description']}",
            parse_mode="Markdown",
            reply_markup=types.ReplyKeyboardRemove()
        )
        await state.clear()

    except ValueError:
        await message.answer("❌ Неверный формат даты. Используйте ДД.ММ.ГГГГ (например: 15.12.2023)")


@router.callback_query(F.data == "view_events")
async def view_events(callback: types.CallbackQuery):
    """Показывает ближайшие события"""
    async with db.async_session() as session:
        user = await session.get(User, callback.from_user.id)

        events = await session.execute(
            f"SELECT * FROM calendar_events WHERE user_id = {user.id} AND event_date >= DATE('now') ORDER BY event_date LIMIT 10"
        )
        events = events.scalars().all()

        if not events:
            await callback.message.answer("📅 У вас нет предстоящих событий.")
            return

        events_text = "📅 Ваши ближайшие события:\n\n"

        for event in events:
            type_emojis = {
                "homework": "📚",
                "test": "🎯",
                "project": "📝",
                "event": "🎉",
                "holiday": "🏖️"
            }

            emoji = type_emojis.get(event.event_type, "📅")
            events_text += (
                f"{emoji} **{event.title}**\n"
                f"📅 {event.event_date.strftime('%d.%m.%Y')}\n"
                f"📝 {event.description}\n\n"
            )

        await callback.message.answer(events_text, parse_mode="Markdown")
    await callback.answer()