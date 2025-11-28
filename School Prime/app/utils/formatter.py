# from typing import List, Dict, Any
#
#
# class MessageFormatter:
#     """Форматирует сообщения в стиле похожем на Century Gothic"""
#
#     @staticmethod
#     def format_schedule_header(day: str) -> str:
#         """Форматирует заголовок расписания"""
#         return f"<b>📅 {day.upper()}</b>\n\n"
#
#     @staticmethod
#     def format_lesson(lesson_number: int, subject: str, time: str, classroom: str) -> str:
#         """Форматирует информацию об уроке"""
#         return (
#             f"<b>{lesson_number}.</b> {subject}\n"
#             f"   🕐 <i>{time}</i> | 🏫 {classroom}\n"
#         )
#
#     @staticmethod
#     def format_current_lesson(subject: str, classroom: str, time_left: str) -> str:
#         """Форматирует текущий урок"""
#         return (
#             f"<b>🎯 СЕЙЧАС:</b>\n\n"
#             f"<b>{subject}</b>\n"
#             f"🏫 {classroom}\n"
#             f"⏰ {time_left}\n"
#         )
#
#     @staticmethod
#     def format_next_lesson(subject: str, classroom: str, time_until: str) -> str:
#         """Форматирует следующий урок"""
#         return (
#             f"<b>🔜 СЛЕДУЮЩИЙ:</b>\n\n"
#             f"<b>{subject}</b>\n"
#             f"🏫 {classroom}\n"
#             f"⏰ Через {time_until}\n"
#         )
#
#     @staticmethod
#     def format_workload_analysis(total_lessons: int, difficult_lessons: int, score: float) -> str:
#         """Форматирует анализ нагрузки"""
#         if score >= 8:
#             emoji = "🔴"
#             status = "ВЫСОКАЯ НАГРУЗКА"
#         elif score >= 5:
#             emoji = "🟡"
#             status = "СРЕДНЯЯ НАГРУЗКА"
#         else:
#             emoji = "🟢"
#             status = "ЛЁГКИЙ ДЕНЬ"
#
#         return (
#             f"<b>{emoji} АНАЛИЗ НАГРУЗКИ</b>\n\n"
#             f"📊 Уроков: <b>{total_lessons}</b>\n"
#             f"🎯 Сложных: <b>{difficult_lessons}</b>\n"
#             f"⚖️ Оценка: <b>{score}/10</b>\n\n"
#             f"<b>{status}</b>\n"
#         )
#
#
# # Глобальный экземпляр
# formatter = MessageFormatter()
import logging
from typing import Union

logger = logging.getLogger(__name__)


class TextFormatter:
    """Класс для форматирования текста в стиле Century Gothic"""

    @staticmethod
    def bold(text: str) -> str:
        """Жирный текст"""
        return f"<b>{text}</b>"

    @staticmethod
    def italic(text: str) -> str:
        """Курсив"""
        return f"<i>{text}</i>"

    @staticmethod
    def underline(text: str) -> str:
        """Подчеркнутый текст"""
        return f"<u>{text}</u>"

    @staticmethod
    def strikethrough(text: str) -> str:
        """Зачеркнутый текст"""
        return f"<s>{text}</s>"

    @staticmethod
    def code(text: str) -> str:
        """Моноширинный текст"""
        return f"<code>{text}</code>"

    @staticmethod
    def pre(text: str) -> str:
        """Преформатированный текст"""
        return f"<pre>{text}</pre>"

    @staticmethod
    def clean_html(text: str) -> str:
        """Очистка текста от HTML тегов"""
        import re
        return re.sub(r'<[^>]+>', '', text)

    @staticmethod
    def century_gothic_style(text: str, style: str = "normal") -> str:
        """
        Стилизация в духе Century Gothic
        Century Gothic характеризуется четкостью, читаемостью и современным видом
        """
        if style == "bold":
            return f"<b>{text}</b>"
        elif style == "italic":
            return f"<i>{text}</i>"
        elif style == "heading":
            return f"<b>🎯 {text}</b>"
        elif style == "subheading":
            return f"<b>📌 {text}</b>"
        elif style == "important":
            return f"<b>🔸 {text}</b>"
        elif style == "success":
            return f"<b>✅ {text}</b>"
        elif style == "warning":
            return f"<b>⚠️ {text}</b>"
        elif style == "error":
            return f"<b>❌ {text}</b>"
        elif style == "info":
            return f"<b>💡 {text}</b>"
        else:
            return text

    @staticmethod
    def format_schedule_header(day: str) -> str:
        """Форматирование заголовка расписания"""
        return f"<b>📅 {day.upper()}</b>"

    @staticmethod
    def format_lesson(lesson_number: int, subject: str, time: str, classroom: str) -> str:
        """Форматирование урока"""
        return f"<b>{lesson_number}.</b> {subject}\n   🕐 {time} | 🏫 {classroom}"

    @staticmethod
    def format_educational_answer(title: str, content: str) -> str:
        """Форматирование образовательного ответа"""
        return f"<b>🎓 {title}</b>\n\n{content}"

    @staticmethod
    def format_workload_analysis(total: int, difficult: int, score: float) -> str:
        """Форматирование анализа нагрузки"""
        if score >= 8:
            emoji = "🔴"
            status = "ВЫСОКАЯ НАГРУЗКА"
        elif score >= 5:
            emoji = "🟡"
            status = "СРЕДНЯЯ НАГРУЗКА"
        else:
            emoji = "🟢"
            status = "ЛЁГКИЙ ДЕНЬ"

        return (
            f"<b>⚖️ АНАЛИЗ НАГРУЗКИ</b>\n\n"
            f"{emoji} <b>{status}</b>\n"
            f"📊 <b>Уроков:</b> {total}\n"
            f"🎯 <b>Сложных:</b> {difficult}\n"
            f"⚖️ <b>Оценка:</b> {score:.1f}/10"
        )


# Глобальный экземпляр форматтера
formatter = TextFormatter()