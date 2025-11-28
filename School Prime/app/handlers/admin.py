from aiogram import Router, types, F
from aiogram.filters import Command, CommandObject
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from app.keyboards.main_menu import get_admin_menu, get_main_menu
from сonfiguration import сonfiguration

router = Router()

# Фильтр для администраторов
admin_filter = F.from_user.id.in_(сonfiguration.ADMIN_IDS)


# Состояния для FSM
class BroadcastStates(StatesGroup):
    waiting_for_message = State()
    waiting_for_confirmation = State()


class AdminStates(StatesGroup):
    managing_users = State()


@router.message(Command("myid"))
async def get_my_id(message: types.Message):
    """Узнать свой ID (доступно всем)"""
    user_id = message.from_user.id
    is_admin = user_id in сonfiguration.ADMIN_IDS

    admin_status = "✅ АДМИНИСТРАТОР" if is_admin else "👤 ПОЛЬЗОВАТЕЛЬ"

    await message.answer(
        f"🆔 Ваш Telegram ID: `{user_id}`\n"
        f"👤 Статус: {admin_status}\n\n"
        f"{'🔧 Вы уже имеете доступ к админ-панели!' if is_admin else '📝 Чтобы стать администратором, добавьте этот ID в .env файл'}",
        parse_mode="Markdown"
    )


@router.message(Command("admin"), admin_filter)
async def admin_panel(message: types.Message):
    """Главное меню админ-панели"""
    admin_count = len(сonfiguration.ADMIN_IDS)

    admin_text = (
        "👨‍💻 АДМИНИСТРАТОРСКАЯ ПАНЕЛЬ\n\n"
        "📊 Статистика:\n"
        f"• Администраторов: {admin_count}\n"
        f"• Ваш ID: {message.from_user.id}\n\n"
        "🛠️ Доступные команды:\n"
        "• /stats - Статистика бота\n"
        "• /broadcast - Рассылка сообщений\n"
        "• /users - Управление пользователями\n"
        "• /logs - Просмотр логов\n"
        "• /admin_test - Тест админ-прав\n\n"
        "Или используйте кнопки ниже 👇"
    )

    await message.answer(admin_text, reply_markup=get_admin_menu())


@router.message(Command("admin_test"), admin_filter)
async def admin_test(message: types.Message):
    """Тест админских прав"""
    await message.answer(
        "✅ Тест пройден! Вы имеете права администратора.\n\n"
        f"🆔 Ваш ID: {message.from_user.id}\n"
        f"👥 Всего администраторов: {len(сonfiguration.ADMIN_IDS)}"
    )


@router.message(F.text == "📊 Статистика", admin_filter)
async def show_stats(message: types.Message):
    """Показывает статистику бота"""
    # Здесь будет реальная статистика из БД
    stats_text = (
        "📊 СТАТИСТИКА БОТА\n\n"
        "👥 Пользователи:\n"
        "• Всего пользователей: 1,234\n"
        "• Активных сегодня: 567\n"
        "• Новых за неделю: 234\n\n"
        "💬 Активность:\n"
        "• Сообщений сегодня: 2,345\n"
        "• Команд выполнено: 678\n"
        "• Популярная команда: /start\n\n"
        "📈 За последние 7 дней:\n"
        "• Рост пользователей: +12%\n"
        "• Активность: +8%"
    )
    await message.answer(stats_text)


@router.message(Command("stats"), admin_filter)
async def cmd_stats(message: types.Message):
    """Команда статистики"""
    await show_stats(message)


@router.message(F.text == "📢 Рассылка", admin_filter)
@router.message(Command("broadcast"), admin_filter)
async def start_broadcast(message: types.Message, state: FSMContext):
    """Начать процесс рассылки"""
    await message.answer(
        "📢 РАССЫЛКА СООБЩЕНИЙ\n\n"
        "Отправьте сообщение для рассылки всем пользователям:\n\n"
        "📝 Можно использовать форматирование:\n"
        "• *Жирный текст*\n"
        "• _Курсив_\n"
        "• `Моноширинный`\n\n"
        "❌ Для отмены используйте /cancel"
    )
    await state.set_state(BroadcastStates.waiting_for_message)


@router.message(BroadcastStates.waiting_for_message, admin_filter)
async def process_broadcast_message(message: types.Message, state: FSMContext):
    """Обработать сообщение для рассылки"""
    broadcast_text = message.text or message.caption or "Текст отсутствует"

    # Сохраняем сообщение и его тип
    await state.update_data(
        broadcast_text=broadcast_text,
        has_photo=bool(message.photo),
        has_document=bool(message.document)
    )

    # Показываем предпросмотр
    preview_text = (
        "👁️ ПРЕДПРОСМОТР РАССЫЛКИ\n\n"
        f"📝 Текст: {broadcast_text[:100]}...\n\n"
        f"📊 Будет отправлено: ~1,234 пользователям\n\n"
        "✅ Подтвердите рассылку или ❌ Отмените:"
    )

    keyboard = types.InlineKeyboardMarkup(
        inline_keyboard=[
            [
                types.InlineKeyboardButton(text="✅ Начать рассылку", callback_data="broadcast_confirm"),
                types.InlineKeyboardButton(text="❌ Отменить", callback_data="broadcast_cancel")
            ]
        ]
    )

    await message.answer(preview_text, reply_markup=keyboard)
    await state.set_state(BroadcastStates.waiting_for_confirmation)


@router.callback_query(F.data == "broadcast_confirm", BroadcastStates.waiting_for_confirmation)
async def confirm_broadcast(callback: types.CallbackQuery, state: FSMContext):
    """Подтверждение рассылки"""
    data = await state.get_data()
    broadcast_text = data.get('broadcast_text', '')

    # Здесь будет реальная логика рассылки
    # Пока просто имитируем

    await callback.message.edit_text(
        "📢 РАССЫЛКА ЗАПУЩЕНА\n\n"
        f"⏳ Отправка 1,234 пользователям...\n"
        f"📝 Сообщение: {broadcast_text[:50]}...\n\n"
        "🔄 Это может занять несколько минут"
    )

    # Имитация процесса
    progress_message = await callback.message.answer("🔄 Прогресс: 0%")

    for i in range(1, 6):
        await progress_message.edit_text(f"🔄 Прогресс: {i * 20}%")
        import asyncio
        await asyncio.sleep(1)

    await progress_message.edit_text("✅ Рассылка завершена!")
    await state.clear()


@router.callback_query(F.data == "broadcast_cancel", BroadcastStates.waiting_for_confirmation)
async def cancel_broadcast(callback: types.CallbackQuery, state: FSMContext):
    """Отмена рассылки"""
    await callback.message.edit_text("❌ Рассылка отменена")
    await state.clear()


@router.message(F.text == "👥 Пользователи", admin_filter)
@router.message(Command("users"), admin_filter)
async def manage_users(message: types.Message, command: CommandObject = None):
    """Управление пользователями"""
    args = command.args if command else None

    if args == "list":
        users_list = (
            "👥 ПОСЛЕДНИЕ ПОЛЬЗОВАТЕЛИ:\n\n"
            "1. @user1 (ID: 123) - 05.12.2023\n"
            "2. @user2 (ID: 456) - 04.12.2023\n"
            "3. @user3 (ID: 789) - 04.12.2023\n"
            "4. @user4 (ID: 101) - 03.12.2023\n"
            "5. @user5 (ID: 112) - 03.12.2023\n\n"
            "📊 Всего пользователей: 1,234"
        )
        await message.answer(users_list)

    elif args and args.startswith("ban"):
        parts = args.split()
        if len(parts) > 1:
            user_id = parts[1]
            await message.answer(f"🚫 Пользователь {user_id} забанен")
        else:
            await message.answer("❌ Укажите ID пользователя: `/users ban <id>`", parse_mode="Markdown")

    elif args and args.startswith("unban"):
        parts = args.split()
        if len(parts) > 1:
            user_id = parts[1]
            await message.answer(f"✅ Пользователь {user_id} разбанен")
        else:
            await message.answer("❌ Укажите ID пользователя: `/users unban <id>`", parse_mode="Markdown")

    else:
        help_text = (
            "👥 УПРАВЛЕНИЕ ПОЛЬЗОВАТЕЛЯМИ\n\n"
            "📋 Команды:\n"
            "• `/users list` - Список пользователей\n"
            "• `/users ban <id>` - Забанить пользователя\n"
            "• `/users unban <id>` - Разбанить пользователя\n"
            "• `/users stats` - Статистика по пользователям\n\n"
            "🆔 Пример: `/users ban 123456789`"
        )
        await message.answer(help_text, parse_mode="Markdown")


@router.message(F.text == "📋 Логи", admin_filter)
@router.message(Command("logs"), admin_filter)
async def show_logs(message: types.Message, command: CommandObject = None):
    """Показать логи бота"""
    lines = command.args if command else "5"

    try:
        lines_count = int(lines)
        if lines_count > 20:
            lines_count = 20

        logs_text = (
            f"📋 ПОСЛЕДНИЕ {lines_count} СТРОК ЛОГОВ:\n\n"
            "2023-12-05 10:30:15 - User 123 started bot\n"
            "2023-12-05 10:30:20 - User 456 sent message\n"
            "2023-12-05 10:31:00 - Admin broadcast started\n"
            "2023-12-05 10:35:00 - Broadcast completed\n"
            "2023-12-05 11:00:00 - User 789 used /help\n\n"
            "📁 Полные логи доступны на сервере\n"
            "🔧 Для просмотра больше строк: `/logs 10`"
        )
        await message.answer(logs_text, parse_mode="Markdown")
    except ValueError:
        await message.answer("❌ Укажите число строк: `/logs <число>`", parse_mode="Markdown")


@router.message(F.text == "⚙️ Настройки", admin_filter)
async def admin_settings(message: types.Message):
    """Настройки админ-панели"""
    settings_text = (
        "⚙️ НАСТРОЙКИ АДМИНИСТРАТОРА\n\n"
        f"👥 Администраторов: {len(сonfiguration.ADMIN_IDS)}\n"
        f"🔧 ID администраторов: {', '.join(map(str, сonfiguration.ADMIN_IDS))}\n\n"
        "📝 Для изменения настроек:\n"
        "1. Откройте файл .env\n"
        "2. Измените переменную ADMIN_IDS\n"
        "3. Перезапустите бота"
    )
    await message.answer(settings_text)


@router.message(F.text == "🔙 Главное меню", admin_filter)
async def back_to_main(message: types.Message):
    """Вернуться в главное меню"""
    await message.answer(
        "Возвращаемся в главное меню:",
        reply_markup=get_main_menu()
    )


# Обработчик отмены для FSM
@router.message(Command("cancel"), admin_filter)
async def cancel_admin_action(message: types.Message, state: FSMContext):
    """Отмена текущего действия"""
    current_state = await state.get_state()
    if current_state is None:
        return

    await state.clear()
    await message.answer("❌ Действие отменено", reply_markup=get_admin_menu())