# from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
#
#
# def get_role_keyboard():
#     """Клавиатура для выбора роли"""
#     return ReplyKeyboardMarkup(
#         keyboard=[
#             [KeyboardButton(text="👨‍🎓 Школьник")],
#             [KeyboardButton(text="🎓 Студент")],
#             [KeyboardButton(text="👨‍🏫 Учитель")]
#         ],
#         resize_keyboard=True
#     )
#
#
# def get_schoolboy_menu():
#     """Меню для школьника"""
#     return ReplyKeyboardMarkup(
#         keyboard=[
#             [KeyboardButton(text="📅 Расписание"), KeyboardButton(text="🕒 Сегодня")],
#             [KeyboardButton(text="📚 Домашние задания"), KeyboardButton(text="📊 Успеваемость")],
#             [KeyboardButton(text="🆔 Мой ID"), KeyboardButton(text="👥 Мой класс")],
#             [KeyboardButton(text="❓ Задать вопрос"), KeyboardButton(text="👁️ Посмотреть расписание")],
#             [KeyboardButton(text="🗓️ Календарь событий")]
#         ],
#         resize_keyboard=True
#     )
#
#
# def get_student_menu():
#     """Меню для студента"""
#     return ReplyKeyboardMarkup(
#         keyboard=[
#             [KeyboardButton(text="📅 Расписание"), KeyboardButton(text="🕒 Сегодня")],
#             [KeyboardButton(text="📚 Задания"), KeyboardButton(text="📊 Сессия")],
#             [KeyboardButton(text="🆔 Мой ID"), KeyboardButton(text="👥 Моя группа")],
#             [KeyboardButton(text="❓ Задать вопрос"), KeyboardButton(text="🆘 Помощь")]
#         ],
#         resize_keyboard=True
#     )
#
#
# def get_teacher_menu():
#     """Меню для учителя"""
#     return ReplyKeyboardMarkup(
#         keyboard=[
#             [KeyboardButton(text="📅 Управление расписанием")],
#             [KeyboardButton(text="👥 Управление классом"), KeyboardButton(text="📊 Успеваемость")],
#             [KeyboardButton(text="📁 Загрузить расписание"), KeyboardButton(text="🔄 Обновить расписание")],
#             [KeyboardButton(text="📢 Объявления"), KeyboardButton(text="❓ Помощь")]
#         ],
#         resize_keyboard=True
#     )
#
#
# def get_admin_menu():
#     """Меню для администраторов"""
#     return ReplyKeyboardMarkup(
#         keyboard=[
#             [KeyboardButton(text="📊 Статистика"), KeyboardButton(text="📢 Рассылка")],
#             [KeyboardButton(text="👥 Пользователи"), KeyboardButton(text="📋 Логи")],
#             [KeyboardButton(text="⚙️ Настройки"), KeyboardButton(text="🔍 Тест прав")],
#             [KeyboardButton(text="🔙 Главное меню")]
#         ],
#         resize_keyboard=True
#     )
#
#
# def get_main_menu(user_type="student"):
#     """Главное меню бота"""
#     if user_type == "teacher":
#         return get_teacher_menu()
#     elif user_type == "student":
#         return get_student_menu()
#     elif user_type == "admin":
#         return get_admin_menu()
#     else:
#         return get_schoolboy_menu()
#
#
# def get_schedule_keyboard():
#     """Клавиатура управления расписанием"""
#     return ReplyKeyboardMarkup(
#         keyboard=[
#             [KeyboardButton(text="📝 Добавить уроки"), KeyboardButton(text="👁️ Посмотреть расписание")],
#             [KeyboardButton(text="🕒 Сегодня"), KeyboardButton(text="✏️ Изменить расписание")],
#             [KeyboardButton(text="🕒 Временные изменения"), KeyboardButton(text="🗑️ Удалить уроки")],
#             [KeyboardButton(text="🔙 Главное меню")]
#         ],
#         resize_keyboard=True
#     )
#
#
# def get_schedule_setup_keyboard():
#     """Клавиатура для настройки расписания"""
#     return ReplyKeyboardMarkup(
#         keyboard=[
#             [KeyboardButton(text="📝 Добавить уроки")],
#             [KeyboardButton(text="👁️ Посмотреть расписание")],
#             [KeyboardButton(text="🔙 Главное меню")]
#         ],
#         resize_keyboard=True
#     )
#
#
# def get_functions_menu():
#     """Меню функций"""
#     return InlineKeyboardMarkup(
#         inline_keyboard=[
#             [InlineKeyboardButton(text="🎲 Случайное число", callback_data="random_number")],
#             [InlineKeyboardButton(text="🕐 Текущее время", callback_data="current_time")],
#             [InlineKeyboardButton(text="📝 Заметки", callback_data="notes")],
#             [InlineKeyboardButton(text="🎯 Викторина", callback_data="quiz")],
#             [InlineKeyboardButton(text="🔧 Еще функции", callback_data="more_functions")]
#         ]
#     )
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

def get_role_keyboard():
    """Клавиатура для выбора роли"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="👨‍🎓 Школьник")],
            [KeyboardButton(text="🎓 Студент")],
            [KeyboardButton(text="👨‍🏫 Учитель")]
        ],
        resize_keyboard=True
    )

def get_schoolboy_menu():
    """Меню для школьника"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🕒 Сегодня")],
            [KeyboardButton(text="📚 Домашние задания"), KeyboardButton(text="📊 Успеваемость")],
            [KeyboardButton(text="🆔 Мой ID"), KeyboardButton(text="👥 Мой класс")],
            [KeyboardButton(text="❓ Задать вопрос"), KeyboardButton(text="👁️ Посмотреть расписание")],
            [KeyboardButton(text="🗓️ Календарь событий"), KeyboardButton(text="⚙️ Настройки")],
            [KeyboardButton(text="🆘 Помощь")]
        ],
        resize_keyboard=True
    )

def get_student_menu():
    """Меню для студента"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📅 Расписание"), KeyboardButton(text="🕒 Сегодня")],
            [KeyboardButton(text="📚 Задания"), KeyboardButton(text="📊 Сессия")],
            [KeyboardButton(text="🆔 Мой ID"), KeyboardButton(text="👥 Моя группа")],
            [KeyboardButton(text="❓ Задать вопрос"), KeyboardButton(text="⚙️ Настройки")],
            [KeyboardButton(text="🆘 Помощь")]
        ],
        resize_keyboard=True
    )

def get_teacher_menu():
    """Меню для учителя"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📅 Расписание"), KeyboardButton(text="📁 Загрузить расписание")],
            [KeyboardButton(text="👥 Управление классом"), KeyboardButton(text="➕ Добавить ученика")],
            [KeyboardButton(text="📢 Объявления"), KeyboardButton(text="🔄 Обновить расписание")],
            [KeyboardButton(text="🕒 Сегодня"), KeyboardButton(text="🗓️ Заметки")],
            [KeyboardButton(text="⚙️ Настройки"), KeyboardButton(text="🆘 Помощь")]
        ],
        resize_keyboard=True
    )

def get_main_menu(user_type="student"):
    # """Главное меню бота"""
    # if user_type == "student":
    #     keyboard = [
    #         [KeyboardButton(text="📅 Настроить расписание"), KeyboardButton(text="👁️ Посмотреть расписание")],
    #         [KeyboardButton(text="🕒 Сегодня"), KeyboardButton(text="🗓️ Календарь событий")],
    #         [KeyboardButton(text="💬 Задать вопрос"), KeyboardButton(text="🆘 Помощь")]
    #     ]
    #
    #     return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)
    return get_schoolboy_menu()


def get_admin_menu():
    """Меню для администраторов"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📊 Статистика"), KeyboardButton(text="📢 Рассылка")],
            [KeyboardButton(text="👥 Пользователи"), KeyboardButton(text="📋 Логи")],
            [KeyboardButton(text="⚙️ Настройки"), KeyboardButton(text="🔍 Тест прав")],
            [KeyboardButton(text="🔙 Главное меню")]
        ],
        resize_keyboard=True
    )


def get_schedule_setup_keyboard():
    """Клавиатура для настройки расписания"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📝 Добавить уроки")],
            [KeyboardButton(text="👁️ Посмотреть расписание")],
            [KeyboardButton(text="🔙 Главное меню")]
        ],
        resize_keyboard=True
    )


def get_schedule_keyboard():
    """Клавиатура управления расписанием"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📝 Добавить уроки"), KeyboardButton(text="👁️ Посмотреть расписание")],
            [KeyboardButton(text="🕒 Сегодня"), KeyboardButton(text="✏️ Изменить расписание")],
            [KeyboardButton(text="🕒 Временные изменения"), KeyboardButton(text="🗑️ Удалить уроки")],
            [KeyboardButton(text="🔙 Главное меню")]
        ],
        resize_keyboard=True
    )


def get_functions_menu():
    """Меню функций"""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="🎲 Случайное число", callback_data="random_number")],
            [InlineKeyboardButton(text="🕐 Текущее время", callback_data="current_time")],
            [InlineKeyboardButton(text="📝 Заметки", callback_data="notes")],
            [InlineKeyboardButton(text="🎯 Викторина", callback_data="quiz")],
            [InlineKeyboardButton(text="🔧 Еще функции", callback_data="more_functions")]
        ]
    )
# from aiogram import types
#
#
# def get_main_menu(user_type="student"):
#     """Главное меню бота"""
#     if user_type == "teacher":
#         keyboard = [
#             [types.KeyboardButton(text="📅 Расписание"), types.KeyboardButton(text="🔄 Замены")],
#             [types.KeyboardButton(text="📚 Задания"), types.KeyboardButton(text="⚖️ Нагрузка")],
#             [types.KeyboardButton(text="📅 Экспорт в календарь"), types.KeyboardButton(text="⚙️ Настройки")]
#         ]
#     else:
#         keyboard = [
#             [types.KeyboardButton(text="📅 Расписание"), types.KeyboardButton(text="🔄 Замены")],
#             [types.KeyboardButton(text="📍 Где следующий урок?"), types.KeyboardButton(text="🕒 Сейчас")],
#             [types.KeyboardButton(text="📚 Домашние задания"), types.KeyboardButton(text="⚖️ Нагрузка")],
#             [types.KeyboardButton(text="📅 Экспорт в календарь"), types.KeyboardButton(text="⚙️ Настройки")]
#         ]
#
#     return types.ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)
#
#
# def get_schedule_keyboard():
#     """Клавиатура для управления расписанием"""
#     keyboard = [
#         [types.KeyboardButton(text="📝 Добавить уроки"), types.KeyboardButton(text="👁️ Посмотреть расписание")],
#         [types.KeyboardButton(text="📍 Где следующий урок?"), types.KeyboardButton(text="🕒 Сейчас")],
#         [types.KeyboardButton(text="🔙 Главное меню")]
#     ]
#     return types.ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)