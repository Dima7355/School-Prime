from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def get_main_menu():
    """Главное меню в современном стиле"""
    keyboard = [
        [KeyboardButton(text="📅 РАСПИСАНИЕ"), KeyboardButton(text="🔄 ЗАМЕНЫ")],
        [KeyboardButton(text="📍 СЛЕДУЮЩИЙ"), KeyboardButton(text="🎯 СЕЙЧАС")],
        [KeyboardButton(text="📚 ЗАДАНИЯ"), KeyboardButton(text="⚖️ НАГРУЗКА")],
        [KeyboardButton(text="⚙️ НАСТРОЙКИ")]
    ]

    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def get_schedule_menu():
    """Меню расписания в современном стиле"""
    keyboard = [
        [KeyboardButton(text="➕ ДОБАВИТЬ УРОК"), KeyboardButton(text="👁️ ПОСМОТРЕТЬ")],
        [KeyboardButton(text="✏️ ИЗМЕНИТЬ"), KeyboardButton(text="🗑️ УДАЛИТЬ")],
        [KeyboardButton(text="🔙 НАЗАД")]
    ]

    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)