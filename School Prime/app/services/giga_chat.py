# import os
# import logging
# from datetime import datetime, timedelta
# from typing import List, Dict, Any, Optional
# import sqlalchemy as sa
#
# # Попытка импорта GigaChat
# try:
#     from gigachat import GigaChat
#     from gigachat.models import Chat, Messages, MessagesRole
#     GIGACHAT_AVAILABLE = True
# except ImportError:
#     GIGACHAT_AVAILABLE = False
#     logging.warning("GigaChat не установлен. AI функции отключены.")
#
# # Безопасный импорт моделей базы данных
# try:
#     from app.database.models import Schedule, User
#     MODELS_AVAILABLE = True
#     logger = logging.getLogger(__name__)
#     logger.info("✅ Модели базы данных успешно импортированы")
# except ImportError as e:
#     logger = logging.getLogger(__name__)
#     logger.warning(f"❌ Модели базы данных недоступны: {e}")
#     MODELS_AVAILABLE = False
#     # Создаем заглушки
#     class Schedule: pass
#     class User: pass
#
# class GigaChatService:
#     """
#     Сервис для работы с GigaChat API
#     Обеспечивает безопасные ответы без галлюцинаций
#     """
#
#     def __init__(self, db_session=None):
#         self.credentials = os.getenv("GIGACHAT_API_KEY")
#         self.db_session = db_session
#         self.client = None
#         self.models_available = MODELS_AVAILABLE  # ✅ ДОБАВЛЕНО
#         self.safe_mode = True  # ✅ ДОБАВЛЕНО значение по умолчанию
#
#         if not self.credentials or not GIGACHAT_AVAILABLE:
#             logger.warning("GIGACHAT_API_KEY не найден или библиотека не установлена. Используется безопасный режим.")
#             self.safe_mode = True
#         else:
#             self.safe_mode = False
#             try:
#                 self.client = GigaChat(credentials=self.credentials, verify_ssl_certs=False)
#                 # Тестовый запрос для проверки подключения
#                 test_chat = Chat(messages=[Messages(role=MessagesRole.USER, content="Тест")])
#                 test_response = self.client.chat(test_chat)
#                 if test_response and test_response.choices:
#                     logger.info("✅ GigaChat клиент успешно инициализирован и работает")
#                 else:
#                     raise Exception("Пустой тестовый ответ от GigaChat")
#             except Exception as e:
#                 logger.error(f"❌ Ошибка инициализации GigaChat: {e}")
#                 self.safe_mode = True
#                 self.client = None
#
#
#     def is_educational_question(self, question: str) -> bool:
#         """
#         Проверяет, относится ли вопрос к учебной тематике
#         """
#         if not question or not isinstance(question, str):
#             return False
#
#         question_lower = question.lower().strip()
#
#         # Учебные темы и предметы
#         educational_subjects = [
#             # История
#             'великая отечественная', 'вторая мировая', 'революция', 'петр i', 'екатерина',
#             'древний мир', 'средневековье', 'новое время', 'история россии', 'всемирная история',
#             'война', 'сражение', 'битва', 'дата', 'событие', 'исторический', 'государство',
#             'царь', 'император', 'князь', 'президент', 'холодная война', 'древняя греция',
#             'древний рим', 'средневековье', 'ренессанс', 'просвещение', 'октябрьская',
#             'февральская', 'гражданская война', 'отечественная война',
#
#             # Естественные науки
#             'фотосинтез', 'клетка', 'атом', 'молекула', 'гравитация', 'электричество',
#             'химическая реакция', 'периодическая система', 'эволюция', 'днк', 'ген',
#             'экосистема', 'климат', 'погода', 'геология', 'ископаемые', 'физика', 'химия',
#             'биология', 'география', 'астрономия',
#
#             # Математика
#             'уравнение', 'функция', 'производная', 'интеграл', 'геометрия', 'алгебра',
#             'теорема', 'аксиома', 'доказательство', 'вероятность', 'статистика', 'математика',
#             'тригонометрия', 'логарифм', 'математический',
#
#             # Литература и языки
#             'литература', 'поэзия', 'проза', 'роман', 'стихотворение', 'биография',
#             'писатель', 'поэт', 'автор', 'произведение', 'герой', 'сюжет', 'композиция',
#             'грамматика', 'синтаксис', 'морфология', 'орфография', 'пунктуация',
#             'существительное', 'глагол', 'прилагательное', 'предложение',
#
#             # Обществознание и другие
#             'общество', 'экономика', 'право', 'политика', 'государство', 'конституция',
#             'закон', 'гражданин', 'демократия', 'культура', 'религия', 'философия',
#             'этика', 'эстетика', 'психология', 'социология'
#         ]
#
#         # Ключевые слова учебного процесса
#         educational_process = [
#             'урок', 'расписание', 'домашнее задание', 'дз', 'учитель', 'класс',
#             'школа', 'учеба', 'предмет', 'ученик', 'школьник', 'студент',
#             'занятие', 'пара', 'лекция', 'семинар', 'уроки', 'занятия',
#             'экзамен', 'тест', 'контрольная', 'зачет', 'сессия', 'аттестация',
#             'оценка', 'отметка', 'балл', 'дневник', 'тетрадь', 'учебник'
#         ]
#
#         # Посторонние темы
#         personal_keywords = [
#             'как дела', 'что делаешь', 'как жизнь', 'привет', 'пока', 'до свидания',
#             'любовь', 'отношения', 'друг', 'подруга', 'семья', 'родители',
#             'деньги', 'работа', 'зарплата', 'купить', 'продать', 'цена',
#             'погода', 'новости', 'политика', 'спорт', 'игра', 'фильм', 'сериал',
#             'музыка', 'хобби', 'отдых', 'развлечение', 'вечеринка', 'отпуск'
#         ]
#
#         # Вопрос считается учебным если:
#         # 1. Содержит учебные термины ИЛИ относится к учебному процессу
#         # 2. Нет явных личных/посторонних ключевых слов
#         # 3. Имеет вопросительную форму или достаточную длину
#
#         has_educational_content = (
#                 any(keyword in question_lower for keyword in educational_subjects) or
#                 any(keyword in question_lower for keyword in educational_process)
#         )
#
#         has_personal_content = any(
#             keyword in question_lower for keyword in personal_keywords
#         )
#
#         # Проверяем, является ли вопросом
#         is_question = any(word in question_lower for word in [
#             'что', 'кто', 'где', 'когда', 'почему', 'зачем', 'как', 'сколько',
#             'какой', 'какая', 'какое', 'какие', 'чем', 'кому', 'кого', 'объясни'
#         ]) or '?' in question
#
#         return (
#                 has_educational_content and
#                 not has_personal_content and
#                 (is_question or len(question_lower) >= 3)
#         )
#
#
#     async def get_response(self, user_message: str, user_id: int, context: List[Dict] = None) -> str:
#         logger.info(f"🔍 Получен вопрос: '{user_message}'")
#         logger.info(f"🔍 Режим safe_mode: {self.safe_mode}")
#         logger.info(f"🔍 GigaChat доступен: {GIGACHAT_AVAILABLE}")
#         logger.info(f"🔍 Клиент инициализирован: {self.client is not None}")
#         """
#         Безопасный ответ на вопросы пользователя
#         """
#         try:
#             # Сначала проверяем, учебный ли вопрос
#             if not self.is_educational_question(user_message):
#                 return await self._get_non_educational_response(user_message)
#
#             # Получаем реальные данные из базы
#             schedule_data = ""
#             current_lesson = None
#             next_lesson = None
#
#             if self.models_available and self.db_session:
#                 try:
#                     schedule_data = await self._get_user_schedule_data(user_id)
#                     current_lesson = await self._get_current_lesson(user_id)
#                     next_lesson = await self._get_next_lesson(user_id)
#                     logger.info(
#                         f"🔍 Данные из БД получены: schedule={bool(schedule_data)}, current={bool(current_lesson)}, next={bool(next_lesson)}")
#                 except Exception as e:
#                     logger.warning(f"Не удалось получить данные из БД: {e}")
#             # schedule_data = await self._get_user_schedule_data(user_id)
#             # current_lesson = await self._get_current_lesson(user_id)
#             # next_lesson = await self._get_next_lesson(user_id)
#
#             if self.safe_mode:
#                 return await self._get_safe_response(user_message, schedule_data, current_lesson, next_lesson)
#
#             # Используем GigaChat для образовательных вопросов
#             system_prompt = self._create_educational_prompt(schedule_data, current_lesson, next_lesson)
#
#             messages = [
#                 Messages(role=MessagesRole.SYSTEM, content=system_prompt)
#             ]
#
#             # Добавляем текущее сообщение пользователя
#             messages.append(Messages(role=MessagesRole.USER, content=user_message))
#
#             chat = Chat(messages=messages)
#             response = self.client.chat(chat)
#
#             # УЛУЧШЕННАЯ ОБРАБОТКА ОТВЕТА
#             if not response or not response.choices:
#                 logger.error("Пустой ответ от GigaChat")
#                 return await self._get_educational_fallback_response(user_message)
#
#             message_content = response.choices[0].message.content
#             if not message_content:
#                 logger.error("Пустое содержание сообщения от GigaChat")
#                 return await self._get_educational_fallback_response(user_message)
#
#             return f"💡 GigaChat Assistant:\n\n{message_content}"
#
#         except Exception as e:
#             logger.error(f"Ошибка получения ответа от GigaChat: {e}")
#             return await self._get_educational_fallback_response(user_message)
#
#     def _create_educational_prompt(self, schedule_data: str, current_lesson, next_lesson) -> str:
#         """Создает промпт для образовательных вопросов"""
#         prompt = """
#         Ты - экспертный помощник по школьным предметам. Отвечай точно и понятно на учебные вопросы.
#
#         ТВОИ ПРИНЦИПЫ:
#         1. Отвечай ТОЛЬКО на вопросы по школьной программе
#         2. Будь точен в фактах
#         3. Объясняй простым языком
#         4. Приводи примеры если нужно
#         5. Структурируй ответ
#         6. Отвечай на русском языке
#         7. Будь точен в фактах (особенно в датах!)
#         8. Если можно ответить кратко не теряя смысла, то отвечай, но ТОЛЬКО если смысл и информативность не теряется
#
#
#         ДОПОЛНИТЕЛЬНАЯ ИНФОРМАЦИЯ:
#         """
#
#         if schedule_data:
#             prompt += f"\nРасписание пользователя:\n{schedule_data}\n"
#
#         prompt += """
#         ЕСЛИ ВОПРОС НЕ ПО ШКОЛЬНОЙ ПРОГРАММЕ: вежливо откажись отвечать
#         ЕСЛИ НЕ ЗНАЕШЬ ОТВЕТ: скажи об этом честно
#         """
#
#         return prompt
#
#     async def _get_educational_fallback_response(self, question: str) -> str:
#         """Резервный ответ на образовательные вопросы"""
#         educational_fallback = {
#             "что такое фотосинтез": (
#                 "🌿 **Фотосинтез** - это процесс, при котором растения используют солнечный свет для создания пищи.\n\n"
#                 "**Основные этапы:**\n"
#                 "• Растения поглощают воду и углекислый газ\n"
#                 "• С помощью хлорофилла и солнечного света создают глюкозу\n"
#                 "• Выделяют кислород как побочный продукт\n\n"
#                 "📝 Формула: 6CO₂ + 6H₂O + свет → C₆H₁₂O₆ + 6O₂"
#             ),
#             "что такое дроби": (
#                 "➗ **Дроби** - это числа, представляющие часть целого.\n\n"
#                 "**Основные понятия:**\n"
#                 "• Числитель (верхняя часть) - сколько частей взяли\n"
#                 "• Знаменатель (нижняя часть) - на сколько частей разделили целое\n"
#                 "• Пример: ¾ - три четверти чего-либо"
#             )
#         }
#
#         question_lower = question.lower().strip()
#         for key, answer in educational_fallback.items():
#             if key in question_lower:
#                 return answer
#
#         return "📚 Я могу ответить на вопросы по школьной программе. Уточните, пожалуйста, тему вопроса."
#
#     async def _get_non_educational_response(self, question: str) -> str:
#         """Ответ на не-учебные вопросы"""
#         return (
#             "❓ Я помогаю с учебными вопросами и расписанием.\n\n"
#             "📚 Спросите меня о:\n"
#             "• Школьных предметах и темах\n"
#             "• Расписании уроков\n"
#             "• Домашних заданиях\n"
#             "• Учебных материалах\n\n"
#             "💡 Например: \"Объясни тему фотосинтеза\" или \"Какое расписание на завтра?\""
#         )
#
#     def _get_non_educational_response(self, question: str) -> str:
#         """Возвращает вежливый отказ для не-учебных вопросов"""
#         question_lower = question.lower()
#
#         # Более информативный ответ
#         educational_examples = [
#             "расписание на завтра",
#             "какой следующий урок",
#             "что задали по математике",
#             "объясни тему фотосинтеза",
#             "когда контрольная по истории"
#         ]
#
#         import random
#         example = random.choice(educational_examples)
#
#         return (
#             "❓ Я специализируюсь на помощи с учебными вопросами и расписанием.\n\n"
#             "📚 Я могу помочь с:\n"
#             "• Расписанием уроков\n"
#             "• Домашними заданиями\n"
#             "• Учебными материалами\n"
#             "• Заменами уроков\n\n"
#             f"💡 Например, спросите: \"{example}\""
#         )
#
#     async def process_change_message(self, message_text: str, user_id: int) -> str:
#         """
#         Обрабатывает сообщения о заменах уроков
#
#         Args:
#             message_text: Текст сообщения о замене
#             user_id: ID пользователя в Telegram
#
#         Returns:
#             str: Результат обработки замены
#         """
#         try:
#             if self.safe_mode:
#                 return await self._process_change_safe(message_text, user_id)
#
#             # Анализируем сообщение с помощью GigaChat
#             system_prompt = """
#             Ты анализируешь сообщения о заменах школьных уроков.
#             Определи:
#             1. Дата изменений (сегодня/завтра/конкретная дата)
#             2. Тип изменения (отмена/замена/смена кабинета)
#             3. Предметы и кабинеты
#             4. Причину если указана
#
#             Ответь в формате JSON:
#             {
#                 "date": "завтра",
#                 "change_type": "cancellation|replacement|room_change",
#                 "original_subject": "математика",
#                 "new_subject": "история",
#                 "classroom": "301",
#                 "reason": "учитель заболел"
#             }
#             """
#
#             messages = [
#                 Messages(role=MessagesRole.SYSTEM, content=system_prompt),
#                 Messages(role=MessagesRole.USER, content=message_text)
#             ]
#
#             chat = Chat(messages=messages)
#             response = self.client.chat(chat)
#             analysis = response.choices[0].message.content
#
#             # Здесь будет логика сохранения изменений в базу
#             # Временно возвращаем анализ
#             return f"✅ Изменение обработано: {analysis}"
#
#         except Exception as e:
#             logger.error(f"Ошибка обработки замены: {e}")
#             return "❌ Не удалось обработать изменение. Проверьте формат сообщения."
#
#     # async def analyze_workload(self, user_id: int) -> str:
#     #     """
#     #     Анализирует учебную нагрузку пользователя
#     #
#     #     Args:
#     #         user_id: ID пользователя в Telegram
#     #
#     #     Returns:
#     #         str: Анализ нагрузки и рекомендации
#     #     """
#     #     try:
#     #         from app.database.models import Schedule, Subject, Homework
#     #
#     #         async with self.db_session() as session:
#     #             # Получаем расписание на завтра
#     #             tomorrow = (datetime.now() + timedelta(days=1)).strftime("%A").lower()
#     #             result = await session.execute(
#     #                 sa.select(Schedule, Subject)
#     #                 .join(Subject, Schedule.subject_id == Subject.id)
#     #                 .where(Schedule.user_id == user_id, Schedule.day_of_week == tomorrow)
#     #                 .order_by(Schedule.lesson_number)
#     #             )
#     #             tomorrow_schedule = result.all()
#     #
#     #             # Получаем домашние задания
#     #             homework_result = await session.execute(
#     #                 sa.select(Homework, Subject)
#     #                 .join(Subject, Homework.subject_id == Subject.id)
#     #                 .where(Homework.user_id == user_id, Homework.is_completed == False)
#     #                 .order_by(Homework.due_date)
#     #             )
#     #             homeworks = homework_result.all()
#     #
#     #         if not tomorrow_schedule:
#     #             return "🎉 Завтра уроков нет! Можно отдохнуть 😊"
#     #
#     #         # Анализируем нагрузку
#     #         total_lessons = len(tomorrow_schedule)
#     #         difficult_lessons = sum(1 for _, subject in tomorrow_schedule if subject.difficulty_level >= 4)
#     #         workload_score = min(10, (total_lessons * 0.5) + (difficult_lessons * 1.5))
#     #
#     #         if self.safe_mode:
#     #             return self._get_workload_recommendation_safe(total_lessons, difficult_lessons, workload_score,
#     #                                                           homeworks)
#     #
#     #         # Используем GigaChat для персонализированных рекомендаций
#     #         schedule_text = "\n".join([f"{lesson.lesson_number}. {subject.name} ({subject.difficulty_level}/5)"
#     #                                    for lesson, subject in tomorrow_schedule])
#     #
#     #         homework_text = "\n".join([f"{subject.name} - {hw.description}" for hw, subject in
#     #                                    homeworks]) if homeworks else "Нет невыполненных ДЗ"
#     #
#     #         system_prompt = f"""
#     #         Ты - помощник школьника. Проанализируй учебную нагрузку на завтра и дай рекомендации в дружеском тоне.
#     #
#     #         Расписание на завтра:
#     #         {schedule_text}
#     #
#     #         Всего уроков: {total_lessons}
#     #         Сложных предметов: {difficult_lessons}
#     #         Оценка нагрузки: {workload_score:.1f}/10
#     #
#     #         Домашние задания:
#     #         {homework_text}
#     #
#     #         Дай конкретные рекомендации по тайм-менеджменту. Будь supportive и мотивирующим!
#     #         Ответь на русском языке.
#     #         """
#     #
#     #         messages = [
#     #             Messages(role=MessagesRole.SYSTEM, content=system_prompt),
#     #             Messages(role=MessagesRole.USER, content="Проанализируй мою нагрузку и дай рекомендации")
#     #         ]
#     #
#     #         chat = Chat(messages=messages)
#     #         response = self.client.chat(chat)
#     #         return response.choices[0].message.content
#     #
#     #     except Exception as e:
#     #         logger.error(f"Ошибка анализа нагрузки: {e}")
#     #         return "❌ Не удалось проанализировать нагрузку."
#     async def analyze_workload(self, user_id: int) -> str:
#         """
#         Анализирует учебную нагрузку пользователя
#         """
#         try:
#             if not self.models_available or not self.db_session:
#                 return "❌ База данных недоступна для анализа нагрузки."
#
#             async with self.db_session() as session:
#                 # Получаем расписание на завтра напрямую по user_id
#                 tomorrow = (datetime.now() + timedelta(days=1)).strftime("%A").lower()
#                 from sqlalchemy import select
#                 result = await session.execute(
#                     select(Schedule).where(
#                         Schedule.user_id == user_id,
#                         Schedule.day_of_week == tomorrow
#                     ).order_by(Schedule.lesson_number)
#                 )
#                 tomorrow_schedule = result.scalars().all()
#
#                 if not tomorrow_schedule:
#                     return "🎉 Завтра уроков нет! Можно отдохнуть 😊"
#
#                 # Анализируем нагрузку
#                 total_lessons = len(tomorrow_schedule)
#
#                 # Простая оценка сложности по названию предмета
#                 difficult_subjects = ['математика', 'физика', 'химия', 'алгебра', 'геометрия', 'информатика']
#                 difficult_lessons = sum(1 for lesson in tomorrow_schedule
#                                         if any(subject in lesson.subject.lower() for subject in difficult_subjects))
#
#                 workload_score = min(10, (total_lessons * 0.5) + (difficult_lessons * 1.5))
#
#                 if self.safe_mode:
#                     return self._get_workload_recommendation_safe(total_lessons, difficult_lessons, workload_score, [])
#
#                 # Используем GigaChat для персонализированных рекомендаций
#                 schedule_text = "\n".join(
#                     [f"{lesson.lesson_number}. {lesson.subject} ({lesson.start_time}-{lesson.end_time})"
#                      for lesson in tomorrow_schedule])
#
#                 system_prompt = f"""
#                 Ты - помощник школьника. Проанализируй учебную нагрузку на завтра и дай рекомендации в дружеском тоне.
#
#                 Расписание на завтра:
#                 {schedule_text}
#
#                 Всего уроков: {total_lessons}
#                 Сложных предметов: {difficult_lessons}
#                 Оценка нагрузки: {workload_score:.1f}/10
#
#                 Дай конкретные рекомендации по тайм-менеджменту. Будь supportive и мотивирующим!
#                 Ответь на русском языке.
#                 """
#
#                 messages = [
#                     Messages(role=MessagesRole.SYSTEM, content=system_prompt),
#                     Messages(role=MessagesRole.USER, content="Проанализируй мою нагрузку и дай рекомендации")
#                 ]
#
#                 chat = Chat(messages=messages)
#                 response = self.client.chat(chat)
#                 return response.choices[0].message.content
#
#         except Exception as e:
#             logger.error(f"Ошибка анализа нагрузки: {e}")
#             return "❌ Не удалось проанализировать нагрузку."
#
#     # ВСПОМОГАТЕЛЬНЫЕ МЕТОДЫ
#     async def _get_user_schedule_data(self, user_id: int) -> str:
#         """Получает расписание пользователя из базы данных"""
#         if not self.db_session or not self.models_available:
#             return ""
#
#         try:
#             async with self.db_session() as session:
#                 # Получаем расписание пользователя напрямую по user_id
#                 from sqlalchemy import select
#                 result = await session.execute(
#                     select(Schedule).where(Schedule.user_id == user_id)
#                     .order_by(Schedule.day_of_week, Schedule.lesson_number)
#                 )
#                 schedules = result.scalars().all()
#
#                 if not schedules:
#                     return "Расписание не найдено"
#
#                 # Форматируем расписание
#                 schedule_text = ""
#                 days = {}
#
#                 for schedule in schedules:
#                     if schedule.day_of_week not in days:
#                         days[schedule.day_of_week] = []
#                     days[schedule.day_of_week].append(schedule)
#
#                 day_order = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday"]
#                 day_names = {
#                     "monday": "ПОНЕДЕЛЬНИК",
#                     "tuesday": "ВТОРНИК",
#                     "wednesday": "СРЕДА",
#                     "thursday": "ЧЕТВЕРГ",
#                     "friday": "ПЯТНИЦА",
#                     "saturday": "СУББОТА"
#                 }
#
#                 for day in day_order:
#                     if day in days:
#                         schedule_text += f"{day_names[day]}:\n"
#                         for lesson in sorted(days[day], key=lambda x: x.lesson_number):
#                             schedule_text += f"{lesson.lesson_number}. {lesson.subject} ({lesson.start_time}-{lesson.end_time}) - {lesson.classroom}\n"
#                         schedule_text += "\n"
#
#                 return schedule_text
#
#         except Exception as e:
#             logger.error(f"Ошибка получения расписания пользователя: {e}")
#             return ""
#
#     async def _get_current_lesson(self, user_id: int) -> Optional[Any]:
#         """Определяет текущий урок по времени"""
#         if not self.models_available or not self.db_session:
#             return None
#
#         try:
#             now = datetime.now()
#             current_time = now.strftime("%H:%M")
#             current_day = now.strftime("%A").lower()
#
#             async with self.db_session() as session:
#                 # Ищем текущий урок напрямую по user_id
#                 from sqlalchemy import select
#                 result = await session.execute(
#                     select(Schedule).where(
#                         Schedule.user_id == user_id,
#                         Schedule.day_of_week == current_day,
#                         Schedule.start_time <= current_time,
#                         Schedule.end_time >= current_time
#                     )
#                 )
#                 current_lesson = result.scalar_one_or_none()
#                 return current_lesson
#
#         except Exception as e:
#             logger.error(f"Ошибка определения текущего урока: {e}")
#             return None
#
#     async def _get_next_lesson(self, user_id: int) -> Optional[Any]:
#         """Определяет следующий урок"""
#         if not self.models_available or not self.db_session:
#             return None
#
#         try:
#             now = datetime.now()
#             current_time = now.strftime("%H:%M")
#             current_day = now.strftime("%A").lower()
#
#             async with self.db_session() as session:
#                 # Ищем следующий урок напрямую по user_id
#                 from sqlalchemy import select
#                 result = await session.execute(
#                     select(Schedule).where(
#                         Schedule.user_id == user_id,
#                         Schedule.day_of_week == current_day,
#                         Schedule.start_time > current_time
#                     )
#                     .order_by(Schedule.start_time)
#                     .limit(1)
#                 )
#                 next_lesson = result.scalar_one_or_none()
#                 return next_lesson
#
#         except Exception as e:
#             logger.error(f"Ошибка определения следующего урока: {e}")
#             return None
#
#     # async def _get_user_schedule_data(self, user_id: int) -> str:
#     #     """Получает расписание пользователя из базы данных"""
#     #     if not self.db_session:
#     #         return ""
#     #
#     #     try:
#     #         from app.database.models import Schedule, Subject
#     #
#     #         async with self.db_session() as session:
#     #             # result = await session.execute(
#     #             #     sa.select(Schedule, Subject)
#     #             #     .join(Subject, Schedule.subject_id == Subject.id)
#     #             #     .where(Schedule.user_id == user_id)
#     #             #     .order_by(Schedule.day_of_week, Schedule.lesson_number)
#     #             # )
#     #             result = await session.execute(
#     #                 sa.select(Schedule).where(Schedule.user_id == User.id)
#     #                 .order_by(Schedule.day_of_week, Schedule.lesson_number)
#     #             )
#     #             schedules = result.all()
#     #
#     #             if not schedules:
#     #                 return "Расписание не найдено"
#     #
#     #             # Форматируем расписание
#     #             schedule_text = ""
#     #             days = {}
#     #
#     #             for schedule, subject in schedules:
#     #                 if schedule.day_of_week not in days:
#     #                     days[schedule.day_of_week] = []
#     #                 days[schedule.day_of_week].append((schedule, subject))
#     #
#     #             day_order = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday"]
#     #             day_names = {
#     #                 "monday": "ПОНЕДЕЛЬНИК",
#     #                 "tuesday": "ВТОРНИК",
#     #                 "wednesday": "СРЕДА",
#     #                 "thursday": "ЧЕТВЕРГ",
#     #                 "friday": "ПЯТНИЦА",
#     #                 "saturday": "СУББОТА"
#     #             }
#     #
#     #             for day in day_order:
#     #                 if day in days:
#     #                     schedule_text += f"{day_names[day]}:\n"
#     #                     for lesson, subject in sorted(days[day], key=lambda x: x[0].lesson_number):
#     #                         schedule_text += f"{lesson.lesson_number}. {subject.name} ({lesson.start_time}-{lesson.end_time}) - {lesson.classroom}\n"
#     #                     schedule_text += "\n"
#     #
#     #             return schedule_text
#     #
#     #     except Exception as e:
#     #         logger.error(f"Ошибка получения расписания пользователя: {e}")
#     #         return ""
#     #
#     # async def _get_current_lesson(self, user_id: int) -> Optional[Any]:
#     #     """Определяет текущий урок по времени"""
#     #     try:
#     #         from app.database.models import Schedule, Subject
#     #
#     #         now = datetime.now()
#     #         current_time = now.strftime("%H:%M")
#     #         current_day = now.strftime("%A").lower()
#     #
#     #         async with self.db_session() as session:
#     #             result = await session.execute(
#     #                 sa.select(Schedule, Subject)
#     #                 .join(Subject, Schedule.subject_id == Subject.id)
#     #                 .where(
#     #                     Schedule.user_id == user_id,
#     #                     Schedule.day_of_week == current_day,
#     #                     Schedule.start_time <= current_time,
#     #                     Schedule.end_time >= current_time
#     #                 )
#     #             )
#     #             current_lesson = result.first()
#     #
#     #             return current_lesson
#     #
#     #     except Exception as e:
#     #         logger.error(f"Ошибка определения текущего урока: {e}")
#     #         return None
#     #
#     # async def _get_next_lesson(self, user_id: int) -> Optional[Any]:
#     #     """Определяет следующий урок"""
#     #     try:
#     #         from app.database.models import Schedule, Subject
#     #
#     #         now = datetime.now()
#     #         current_time = now.strftime("%H:%M")
#     #         current_day = now.strftime("%A").lower()
#     #
#     #         async with self.db_session() as session:
#     #             result = await session.execute(
#     #                 sa.select(Schedule, Subject)
#     #                 .join(Subject, Schedule.subject_id == Subject.id)
#     #                 .where(
#     #                     Schedule.user_id == user_id,
#     #                     Schedule.day_of_week == current_day,
#     #                     Schedule.start_time > current_time
#     #                 )
#     #                 .order_by(Schedule.start_time)
#     #                 .limit(1)
#     #             )
#     #             next_lesson = result.first()
#     #
#     #             return next_lesson
#     #
#     #     except Exception as e:
#     #         logger.error(f"Ошибка определения следующего урока: {e}")
#     #         return None
#
#     async def _get_safe_response(self, user_message: str, schedule_data: str, current_lesson, next_lesson) -> str:
#         """Безопасные ответы без GigaChat"""
#         user_message_lower = user_message.lower()
#
#         # Расписание
#         if any(word in user_message_lower for word in ['расписание', 'уроки', 'занятия', 'расписания']):
#             if schedule_data:
#                 return f"<b>📅 ВАШЕ РАСПИСАНИЕ:</b>\n\n{schedule_data}"
#             else:
#                 return "❌ Расписание не найдено. Сначала добавьте уроки через меню настроек."
#
#         # Следующий урок
#         elif any(word in user_message_lower for word in ['следующий', 'дальше', 'куда идти', 'что дальше']):
#             if next_lesson:
#                 lesson, subject = next_lesson
#                 return f"<b>🔜 СЛЕДУЮЩИЙ УРОК:</b>\n\n{subject.name}\n🏫 {lesson.classroom}\n🕐 {lesson.start_time}-{lesson.end_time}"
#             else:
#                 return "🎉 Уроков больше нет сегодня! Можно отдыхать!"
#
#         # Текущий урок
#         elif any(word in user_message_lower for word in ['сейчас', 'текущий', 'какой урок', 'где я']):
#             if current_lesson:
#                 lesson, subject = current_lesson
#                 time_left = self._calculate_time_left(lesson.end_time)
#                 return f"<b>🎯 СЕЙЧАС:</b>\n\n{subject.name}\n🏫 {lesson.classroom}\n⏰ {time_left}"
#             else:
#                 return "📚 Сейчас нет уроков."
#
#         # Кабинет
#         elif any(word in user_message_lower for word in ['кабинет', 'аудитория', 'где']):
#             if current_lesson:
#                 lesson, subject = current_lesson
#                 return f"<b>🏫 СЕЙЧАС:</b>\n{subject.name} в кабинете {lesson.classroom}"
#             elif next_lesson:
#                 lesson, subject = next_lesson
#                 return f"<b>🔜 СЛЕДУЮЩИЙ:</b>\n{subject.name} в кабинете {lesson.classroom}"
#             else:
#                 return "📅 Информация о кабинетах недоступна. Сначала настройте расписание."
#
#         # Общий ответ
#         return "🤖 Я могу помочь с расписанием, заменами уроков и планированием нагрузки. Используйте кнопки меню или команду /help!"
#
#     def _get_workload_recommendation_safe(self, total_lessons: int, difficult_lessons: int, workload_score: float,
#                                           homeworks: list) -> str:
#         """Безопасные рекомендации по нагрузке"""
#         if workload_score >= 8:
#             mood = "🔴 ВЫСОКАЯ НАГРУЗКА"
#             advice = "Начни готовиться сегодня вечером. Разбей задания на части по 25 минут с перерывами."
#         elif workload_score >= 5:
#             mood = "🟡 СРЕДНЯЯ НАГРУЗКА"
#             advice = "Планируй время разумно. Начни с самых сложных предметов."
#         else:
#             mood = "🟢 ЛЁГКИЙ ДЕНЬ"
#             advice = "Можно распределить задания равномерно или отдохнуть дополнительно."
#
#         response = f"<b>⚖️ АНАЛИЗ НАГРУЗКИ</b>\n\n"
#         response += f"{mood}\n"
#         response += f"📊 <b>Уроков:</b> {total_lessons}\n"
#         response += f"🎯 <b>Сложных:</b> {difficult_lessons}\n"
#         response += f"⚖️ <b>Оценка:</b> {workload_score:.1f}/10\n\n"
#         response += f"💡 <b>СОВЕТ:</b> {advice}"
#
#         if homeworks:
#             response += f"\n\n<b>📚 ДОМАШНИЕ ЗАДАНИЯ:</b>\n"
#             for hw, subject in homeworks[:3]:  # Показываем первые 3
#                 response += f"• {subject.name}: {hw.description}\n"
#
#         return response
#
#     def _create_system_prompt(self, schedule_data: str, current_lesson, next_lesson) -> str:
#         """Создает системный промпт для работы с расписанием"""
#         prompt = """
#         Ты - умный помощник школьника. Ты помогаешь ориентироваться в расписании, НЕ выдумывай информацию!
#
#         КРИТИЧЕСКИ ВАЖНО: Отвечай ТОЛЬКО на основе предоставленных данных. Если данных нет - говори "Информация не найдена".
#
#         Доступные данные:
#         """
#
#         if schedule_data:
#             prompt += f"\nРасписание:\n{schedule_data}\n"
#         else:
#             prompt += "\nРасписание: Не найдено\n"
#
#         if current_lesson:
#             lesson, subject = current_lesson
#             prompt += f"\nТекущий урок: {subject.name} в {lesson.classroom} (до {lesson.end_time})\n"
#
#         if next_lesson:
#             lesson, subject = next_lesson
#             prompt += f"\nСледующий урок: {subject.name} в {lesson.classroom} (в {lesson.start_time})\n"
#
#         prompt += """
#         Правила ответов:
#         - Будь кратким и понятным
#         - Указывай конкретные кабинеты и время
#         - Не придумывай уроки которых нет
#         - Если не уверен - говори "Уточните вопрос"
#         - Отвечай на русском языке
#         - Используй эмодзи для наглядности
#         """
#
#         return prompt
#
#     async def _process_change_safe(self, message_text: str, user_id: int) -> str:
#         """Безопасная обработка замен без GigaChat"""
#         return "✅ Сообщение о замене получено. Функция обработки замен временно недоступна."
#
#     def _calculate_time_left(self, end_time: str) -> str:
#         """Вычисляет оставшееся время до конца урока"""
#         try:
#             now = datetime.now()
#             end = datetime.strptime(end_time, "%H:%M").replace(
#                 year=now.year, month=now.month, day=now.day
#             )
#
#             if end < now:
#                 return "Урок закончился"
#
#             time_left = end - now
#             minutes = int(time_left.total_seconds() // 60)
#
#             if minutes < 1:
#                 return "Менее минуты"
#             elif minutes == 1:
#                 return "1 минута"
#             elif minutes < 60:
#                 return f"{minutes} минут"
#             else:
#                 hours = minutes // 60
#                 mins = minutes % 60
#                 return f"{hours}ч {mins}м"
#
#         except Exception:
#             return "Неизвестно"
#
#
# # Глобальный экземпляр сервиса
# giga_chat_service = GigaChatService()
#
#
# def init_giga_chat_service(db_session):
#     """Инициализирует сервис с сессией базы данных"""
#     global giga_chat_service
#     giga_chat_service = GigaChatService(db_session)
#     return giga_chat_service
import os
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
import sqlalchemy as sa

try:
    from gigachat import GigaChat
    from gigachat.models import Chat, Messages, MessagesRole

    GIGACHAT_AVAILABLE = True
except ImportError:
    GIGACHAT_AVAILABLE = False
    logging.warning("GigaChat не установлен. AI функции отключены.")

# Безопасный импорт моделей базы данных
try:
    from app.database.models import Schedule
    from app.database.database import db

    MODELS_AVAILABLE = True
    logger = logging.getLogger(__name__)
    logger.info("✅ Модели базы данных успешно импортированы")
except ImportError as e:
    logger = logging.getLogger(__name__)
    logger.warning(f"❌ Модели базы данных недоступны: {e}")
    MODELS_AVAILABLE = False


    # Создаем заглушки
    class Schedule:
        pass


class GigaChatService:
    """
    Сервис для работы с GigaChat API
    Обеспечивает ответы на вопросы об уроках на основе данных из базы
    """

    def __init__(self, db_session=None):
        self.credentials = os.getenv("GIGACHAT_API_KEY")
        self.db_session = db_session or db
        self.client = None
        self.models_available = MODELS_AVAILABLE
        self.safe_mode = True

        if not self.credentials or not GIGACHAT_AVAILABLE:
            logger.warning("GIGACHAT_API_KEY не найден. Используется безопасный режим.")
            self.safe_mode = True
        else:
            try:
                self.client = GigaChat(credentials=self.credentials, verify_ssl_certs=False)
                self.safe_mode = False
                logger.info("✅ GigaChat клиент успешно инициализирован")
            except Exception as e:
                logger.error(f"❌ Ошибка инициализации GigaChat: {e}")
                self.safe_mode = True

    def is_educational_question(self, question: str) -> bool:
        """
        Проверяет, относится ли вопрос к учебной тематике
        """
        if not question or not isinstance(question, str):
            return False

        question_lower = question.lower().strip()

        # Учебные темы и предметы
        educational_subjects = [
            # История
            'великая отечественная', 'вторая мировая', 'революция', 'петр i', 'екатерина',
            'древний мир', 'средневековье', 'новое время', 'история россии', 'всемирная история',
            'война', 'сражение', 'битва', 'дата', 'событие', 'исторический', 'государство',
            'царь', 'император', 'князь', 'президент', 'холодная война', 'древняя греция',
            'древний рим', 'средневековье', 'ренессанс', 'просвещение', 'октябрьская',
            'февральская', 'гражданская война', 'отечественная война',

            # Естественные науки
            'фотосинтез', 'клетка', 'атом', 'молекула', 'гравитация', 'электричество',
            'химическая реакция', 'периодическая система', 'эволюция', 'днк', 'ген',
            'экосистема', 'климат', 'погода', 'геология', 'ископаемые', 'физика', 'химия',
            'биология', 'география', 'астрономия',

            # Математика
            'уравнение', 'функция', 'производная', 'интеграл', 'геометрия', 'алгебра',
            'теорема', 'аксиома', 'доказательство', 'вероятность', 'статистика', 'математика',
            'тригонометрия', 'логарифм', 'математический',

            # Литература и языки
            'литература', 'поэзия', 'проза', 'роман', 'стихотворение', 'биография',
            'писатель', 'поэт', 'автор', 'произведение', 'герой', 'сюжет', 'композиция',
            'грамматика', 'синтаксис', 'морфология', 'орфография', 'пунктуация',
            'существительное', 'глагол', 'прилагательное', 'предложение',

            # Обществознание и другие
            'общество', 'экономика', 'право', 'политика', 'государство', 'конституция',
            'закон', 'гражданин', 'демократия', 'культура', 'религия', 'философия',
            'этика', 'эстетика', 'психология', 'социология'
        ]

        # Ключевые слова учебного процесса
        educational_process = [
            'урок', 'расписание', 'домашнее задание', 'дз', 'учитель', 'класс',
            'школа', 'учеба', 'предмет', 'ученик', 'школьник', 'студент',
            'занятие', 'пара', 'лекция', 'семинар', 'уроки', 'занятия',
            'экзамен', 'тест', 'контрольная', 'зачет', 'сессия', 'аттестация',
            'оценка', 'отметка', 'балл', 'дневник', 'тетрадь', 'учебник'
        ]

        # Посторонние темы
        personal_keywords = [
            'как дела', 'что делаешь', 'как жизнь', 'привет', 'пока', 'до свидания',
            'любовь', 'отношения', 'друг', 'подруга', 'семья', 'родители',
            'деньги', 'работа', 'зарплата', 'купить', 'продать', 'цена',
            'погода', 'новости', 'политика', 'спорт', 'игра', 'фильм', 'сериал',
            'музыка', 'хобби', 'отдых', 'развлечение', 'вечеринка', 'отпуск'
        ]

        # Вопрос считается учебным если:
        has_educational_content = (
                any(keyword in question_lower for keyword in educational_subjects) or
                any(keyword in question_lower for keyword in educational_process)
        )

        has_personal_content = any(
            keyword in question_lower for keyword in personal_keywords
        )

        # Проверяем, является ли вопросом
        is_question = any(word in question_lower for word in [
            'что', 'кто', 'где', 'когда', 'почему', 'зачем', 'как', 'сколько',
            'какой', 'какая', 'какое', 'какие', 'чем', 'кому', 'кого', 'объясни',
            'поставь', 'замени', 'измени', 'добавь', 'убери'
        ]) or '?' in question

        return (
                has_educational_content and
                not has_personal_content and
                (is_question or len(question_lower) >= 3)
        )

    async def get_response(self, user_message: str, user_id: int, context: List[Dict] = None) -> str:
        """
        Ответ на вопросы пользователя с использованием данных из базы
        """
        try:
            logger.info(f"🔍 Получен вопрос: '{user_message}' от user_id: {user_id}")

            # Сначала проверяем, учебный ли вопрос
            if not self.is_educational_question(user_message):
                return await self._get_non_educational_response(user_message)

            # Получаем данные из базы
            schedule_data = await self._get_user_schedule_data(user_id)
            current_lesson = await self._get_current_lesson(user_id)
            next_lesson = await self._get_next_lesson(user_id)
            today_schedule = await self._get_today_schedule(user_id)
            tomorrow_schedule = await self._get_tomorrow_schedule(user_id)

            logger.info(
                f"🔍 Данные из БД: schedule={bool(schedule_data)}, current={bool(current_lesson)}, next={bool(next_lesson)}")

            # Если безопасный режим - используем простые ответы
            if self.safe_mode or not GIGACHAT_AVAILABLE:
                return await self._get_safe_response(user_message, schedule_data, current_lesson, next_lesson,
                                                     today_schedule, tomorrow_schedule)

            # Используем GigaChat для сложных вопросов
            system_prompt = self._create_system_prompt(schedule_data, current_lesson, next_lesson, today_schedule,
                                                       tomorrow_schedule)

            messages = [
                Messages(role=MessagesRole.SYSTEM, content=system_prompt),
                Messages(role=MessagesRole.USER, content=user_message)
            ]

            chat = Chat(messages=messages)

            # Асинхронный вызов GigaChat
            import asyncio
            from functools import partial
            loop = asyncio.get_event_loop()
            response = await loop.run_in_executor(
                None, partial(self.client.chat, chat)
            )

            # Обработка ответа
            if not response or not response.choices:
                logger.error("Пустой ответ от GigaChat")
                return await self._get_safe_response(user_message, schedule_data, current_lesson, next_lesson,
                                                     today_schedule, tomorrow_schedule)

            message_content = response.choices[0].message.content
            if not message_content:
                logger.error("Пустое содержание сообщения от GigaChat")
                return await self._get_safe_response(user_message, schedule_data, current_lesson, next_lesson,
                                                     today_schedule, tomorrow_schedule)

            # Добавляем эмодзи к ответу
            return f"💡 {message_content}"

        except Exception as e:
            logger.error(f"Ошибка получения ответа от GigaChat: {e}")
            return await self._get_educational_fallback_response(user_message)

    def _create_system_prompt(self, schedule_data: str, current_lesson, next_lesson, today_schedule: str,
                              tomorrow_schedule: str) -> str:
        """Создает системный промпт с данными из базы"""
        prompt = """
        Ты - умный помощник школьника. Отвечай на вопросы о расписании уроков, используя ТОЛЬКО предоставленные данные.

        КРИТИЧЕСКИ ВАЖНО:
        - Отвечай ТОЛЬКО на основе предоставленных данных
        - НИКОГДА не придумывай уроки, время или кабинеты
        - Если данных нет - говори "Информация не найдена в расписании"
        - Будь точным в информации о времени и кабинетах
        

        ДОСТУПНЫЕ ДАННЫЕ:
        """

        if schedule_data:
            prompt += f"\n=== ПОЛНОЕ РАСПИСАНИЕ ===\n{schedule_data}\n"
        else:
            prompt += "\n=== ПОЛНОЕ РАСПИСАНИЕ ===\nРасписание не найдено\n"

        if today_schedule:
            prompt += f"\n=== РАСПИСАНИЕ НА СЕГОДНЯ ===\n{today_schedule}\n"

        if tomorrow_schedule:
            prompt += f"\n=== РАСПИСАНИЕ НА ЗАВТРА ===\n{tomorrow_schedule}\n"

        if current_lesson:
            prompt += f"\n=== ТЕКУЩИЙ УРОК ===\n{current_lesson.subject} в кабинете {current_lesson.classroom} (до {current_lesson.end_time})\n"

        if next_lesson:
            prompt += f"\n=== СЛЕДУЮЩИЙ УРОК ===\n{next_lesson.subject} в кабинете {next_lesson.classroom} (в {next_lesson.start_time})\n"

        prompt += """
        ПРАВИЛА ОТВЕТОВ:
        1. На вопросы "какой урок сейчас/следующий" - используй данные о текущем/следующем уроке
        2. На вопросы "что сегодня/завтра" - используй расписание на сегодня/завтра
        3. На вопросы о конкретном дне - ищи в полном расписании
        4. На вопросы о предметах/кабинетах - используй точные данные из расписания
        5. На запросы об изменениях ("поставь", "замени") - объясни, что нужно использовать меню бота
        6. Если информация не найдена - сообщи об этом вежливо
        
        ТВОИ ПРИНЦИПЫ:
        1. Отвечай ТОЛЬКО на вопросы по школьной программе
        2. Будь точен в фактах
        3. Объясняй простым языком
        4. Приводи примеры если нужно
        5. Структурируй ответ
        6. Отвечай на русском языке
        7. Будь точен в фактах (особенно в датах!)
        8. Если можно ответить кратко не теряя смысла, то отвечай, но ТОЛЬКО если смысл и информативность не теряется

        Будь дружелюбным, кратким и полезным! Используй эмодзи для наглядности.
        """

        return prompt

    async def _get_user_schedule_data(self, user_id: int) -> str:
        """Получает полное расписание пользователя из базы данных"""
        if not self.models_available:
            return ""

        try:
            async with self.db_session.async_session() as session:
                from sqlalchemy import select

                result = await session.execute(
                    select(Schedule).where(Schedule.user_id == user_id)
                    .order_by(Schedule.day_of_week, Schedule.lesson_number)
                )
                schedules = result.scalars().all()

                if not schedules:
                    return ""

                # Форматируем расписание
                schedule_text = ""
                days = {}

                for schedule in schedules:
                    if schedule.day_of_week not in days:
                        days[schedule.day_of_week] = []
                    days[schedule.day_of_week].append(schedule)

                day_names = {
                    "monday": "ПОНЕДЕЛЬНИК",
                    "tuesday": "ВТОРНИК",
                    "wednesday": "СРЕДА",
                    "thursday": "ЧЕТВЕРГ",
                    "friday": "ПЯТНИЦА",
                    "saturday": "СУББОТА"
                }

                day_order = ["monday", "tuesday", "wednesday", "thursday", "friday", "saturday"]

                for day in day_order:
                    if day in days:
                        schedule_text += f"{day_names[day]}:\n"
                        for lesson in sorted(days[day], key=lambda x: x.lesson_number):
                            schedule_text += f"{lesson.lesson_number}. {lesson.subject} ({lesson.start_time}-{lesson.end_time}) - каб. {lesson.classroom}\n"
                        schedule_text += "\n"

                return schedule_text

        except Exception as e:
            logger.error(f"Ошибка получения расписания пользователя: {e}")
            return ""

    async def _get_today_schedule(self, user_id: int) -> str:
        """Получает расписание на сегодня"""
        if not self.models_available:
            return ""

        try:
            from datetime import datetime
            day_mapping = {
                0: "monday", 1: "tuesday", 2: "wednesday",
                3: "thursday", 4: "friday", 5: "saturday", 6: "sunday"
            }

            today_weekday = datetime.now().weekday()
            today_en = day_mapping.get(today_weekday, "monday")

            async with self.db_session.async_session() as session:
                from sqlalchemy import select

                result = await session.execute(
                    select(Schedule).where(
                        Schedule.user_id == user_id,
                        Schedule.day_of_week == today_en
                    ).order_by(Schedule.lesson_number)
                )
                schedules = result.scalars().all()

                if not schedules:
                    return ""

                schedule_text = f"Расписание на сегодня:\n"
                for lesson in schedules:
                    schedule_text += f"{lesson.lesson_number}. {lesson.subject} ({lesson.start_time}-{lesson.end_time}) - каб. {lesson.classroom}\n"

                return schedule_text

        except Exception as e:
            logger.error(f"Ошибка получения расписания на сегодня: {e}")
            return ""

    async def _get_tomorrow_schedule(self, user_id: int) -> str:
        """Получает расписание на завтра"""
        if not self.models_available:
            return ""

        try:
            from datetime import datetime, timedelta
            day_mapping = {
                0: "monday", 1: "tuesday", 2: "wednesday",
                3: "thursday", 4: "friday", 5: "saturday", 6: "sunday"
            }

            tomorrow_weekday = (datetime.now() + timedelta(days=1)).weekday()
            tomorrow_en = day_mapping.get(tomorrow_weekday, "monday")

            async with self.db_session.async_session() as session:
                from sqlalchemy import select

                result = await session.execute(
                    select(Schedule).where(
                        Schedule.user_id == user_id,
                        Schedule.day_of_week == tomorrow_en
                    ).order_by(Schedule.lesson_number)
                )
                schedules = result.scalars().all()

                if not schedules:
                    return ""

                schedule_text = f"Расписание на завтра:\n"
                for lesson in schedules:
                    schedule_text += f"{lesson.lesson_number}. {lesson.subject} ({lesson.start_time}-{lesson.end_time}) - каб. {lesson.classroom}\n"

                return schedule_text

        except Exception as e:
            logger.error(f"Ошибка получения расписания на завтра: {e}")
            return ""

    async def _get_current_lesson(self, user_id: int) -> Optional[Any]:
        """Определяет текущий урок по времени"""
        if not self.models_available:
            return None

        try:
            now = datetime.now()
            current_time = now.strftime("%H:%M")
            current_day = now.strftime("%A").lower()

            async with self.db_session.async_session() as session:
                from sqlalchemy import select

                result = await session.execute(
                    select(Schedule).where(
                        Schedule.user_id == user_id,
                        Schedule.day_of_week == current_day,
                        Schedule.start_time <= current_time,
                        Schedule.end_time >= current_time
                    )
                )
                current_lesson = result.scalar_one_or_none()
                return current_lesson

        except Exception as e:
            logger.error(f"Ошибка определения текущего урока: {e}")
            return None

    async def _get_next_lesson(self, user_id: int) -> Optional[Any]:
        """Определяет следующий урок"""
        if not self.models_available:
            return None

        try:
            now = datetime.now()
            current_time = now.strftime("%H:%M")
            current_day = now.strftime("%A").lower()

            async with self.db_session.async_session() as session:
                from sqlalchemy import select

                result = await session.execute(
                    select(Schedule).where(
                        Schedule.user_id == user_id,
                        Schedule.day_of_week == current_day,
                        Schedule.start_time > current_time
                    )
                    .order_by(Schedule.start_time)
                    .limit(1)
                )
                next_lesson = result.scalar_one_or_none()
                return next_lesson

        except Exception as e:
            logger.error(f"Ошибка определения следующего урока: {e}")
            return None

    async def _get_safe_response(self, user_message: str, schedule_data: str, current_lesson, next_lesson,
                                 today_schedule: str, tomorrow_schedule: str) -> str:
        """Безопасные ответы без GigaChat"""
        user_message_lower = user_message.lower()

        # Запросы на изменения расписания
        if any(word in user_message_lower for word in
               ['поставь', 'замени', 'измени', 'добавь', 'убери', 'отмени', 'временно']):
            return (
                "🔄 <b>Для изменений в расписании используйте меню:</b>\n\n"
                "1. 📅 <b>Настроить расписание</b> - для добавления/изменения уроков\n"
                "2. 🕒 <b>Добавить временные изменения</b> - для замен на конкретную дату\n"
                "3. ✏️ <b>Изменить расписание</b> - для редактирования существующих уроков\n\n"
                "💡 Я могу помочь посмотреть текущее расписание или ответить на вопросы об уроках!"
            )

        # Текущий урок
        if any(word in user_message_lower for word in ['сейчас', 'текущий', 'какой урок', 'где я']):
            if current_lesson:
                time_left = self._calculate_time_left(current_lesson.end_time)
                return (
                    f"🎯 <b>СЕЙЧАС:</b>\n\n"
                    f"{current_lesson.subject}\n"
                    f"🏫 Кабинет {current_lesson.classroom}\n"
                    f"⏰ Осталось: {time_left}"
                )
            else:
                return "📚 Сейчас нет уроков."

        # Следующий урок
        elif any(word in user_message_lower for word in ['следующий', 'дальше', 'что дальше']):
            if next_lesson:
                return (
                    f"🔜 <b>СЛЕДУЮЩИЙ УРОК:</b>\n\n"
                    f"{next_lesson.subject}\n"
                    f"🏫 Кабинет {next_lesson.classroom}\n"
                    f"🕐 {next_lesson.start_time}-{next_lesson.end_time}"
                )
            else:
                return "🎉 Уроков больше нет сегодня!"

        # Сегодня
        elif any(word in user_message_lower for word in ['сегодня', 'что сегодня']):
            if today_schedule:
                return f"<b>📅 СЕГОДНЯ:</b>\n\n{today_schedule}"
            else:
                return "📅 На сегодня уроков нет!"

        # Завтра
        elif any(word in user_message_lower for word in ['завтра', 'что завтра']):
            if tomorrow_schedule:
                return f"<b>📅 ЗАВТРА:</b>\n\n{tomorrow_schedule}"
            else:
                return "📅 На завтра уроков нет!"

        # Полное расписание
        elif any(word in user_message_lower for word in ['расписание', 'все уроки']):
            if schedule_data:
                return f"<b>📅 ВАШЕ РАСПИСАНИЕ:</b>\n\n{schedule_data}"
            else:
                return "❌ Расписание не найдено. Добавьте уроки через меню настроек."

        # Общий ответ
        return await self._get_educational_fallback_response(user_message)

    async def _get_educational_fallback_response(self, question: str) -> str:
        """Резервный ответ на образовательные вопросы"""
        educational_fallback = {
            "что такое фотосинтез": (
                "🌿 **Фотосинтез** - это процесс, при котором растения используют солнечный свет для создания пищи.\n\n"
                "**Основные этапы:**\n"
                "• Растения поглощают воду и углекислый газ\n"
                "• С помощью хлорофилла и солнечного света создают глюкозу\n"
                "• Выделяют кислород как побочный продукт\n\n"
                "📝 Формула: 6CO₂ + 6H₂O + свет → C₆H₁₂O₆ + 6O₂"
            ),
            "что такое дроби": (
                "➗ **Дроби** - это числа, представляющие часть целого.\n\n"
                "**Основные понятия:**\n"
                "• Числитель (верхняя часть) - сколько частей взяли\n"
                "• Знаменатель (нижняя часть) - на сколько частей разделили целое\n"
                "• Пример: ¾ - три четверти чего-либо"
            )
        }

        question_lower = question.lower().strip()
        for key, answer in educational_fallback.items():
            if key in question_lower:
                return answer

        return "📚 Я могу ответить на вопросы по школьной программе. Уточните, пожалуйста, тему вопроса."

    async def _get_non_educational_response(self, question: str) -> str:
        """Ответ на не-учебные вопросы"""
        return (
            "❓ Я помогаю с учебными вопросами и расписанием.\n\n"
            "📚 Спросите меня о:\n"
            "• Школьных предметах и темах\n"
            "• Расписании уроков\n"
            "• Домашних заданиях\n"
            "• Учебных материалах\n\n"
            "💡 Например: \"Объясни тему фотосинтеза\" или \"Какое расписание на завтра?\""
        )

    async def process_change_message(self, message_text: str, user_id: int) -> str:
        """
        Обрабатывает сообщения о заменах уроков
        """
        try:
            if self.safe_mode:
                return await self._process_change_safe(message_text, user_id)

            # Анализируем сообщение с помощью GigaChat
            system_prompt = """
            Ты анализируешь сообщения о заменах школьных уроков. 
            Определи: 
            1. Дата изменений (сегодня/завтра/конкретная дата)
            2. Тип изменения (отмена/замена/смена кабинета)
            3. Предметы и кабинеты
            4. Причину если указана

            Ответь в формате JSON:
            {
                "date": "завтра",
                "change_type": "cancellation|replacement|room_change",
                "original_subject": "математика",
                "new_subject": "история",
                "classroom": "301",
                "reason": "учитель заболел"
            }
            """

            messages = [
                Messages(role=MessagesRole.SYSTEM, content=system_prompt),
                Messages(role=MessagesRole.USER, content=message_text)
            ]

            chat = Chat(messages=messages)
            response = self.client.chat(chat)
            analysis = response.choices[0].message.content

            return f"✅ Изменение обработано: {analysis}"

        except Exception as e:
            logger.error(f"Ошибка обработки замены: {e}")
            return "❌ Не удалось обработать изменение. Проверьте формат сообщения."

    async def analyze_workload(self, user_id: int) -> str:
        """
        Анализирует учебную нагрузку пользователя
        """
        try:
            if not self.models_available:
                return "❌ База данных недоступна для анализа нагрузки."

            async with self.db_session.async_session() as session:
                # Получаем расписание на завтра
                tomorrow = (datetime.now() + timedelta(days=1)).strftime("%A").lower()
                from sqlalchemy import select
                result = await session.execute(
                    select(Schedule).where(
                        Schedule.user_id == user_id,
                        Schedule.day_of_week == tomorrow
                    ).order_by(Schedule.lesson_number)
                )
                tomorrow_schedule = result.scalars().all()

                if not tomorrow_schedule:
                    return "🎉 Завтра уроков нет! Можно отдохнуть 😊"

                # Анализируем нагрузку
                total_lessons = len(tomorrow_schedule)

                # Простая оценка сложности по названию предмета
                difficult_subjects = ['математика', 'физика', 'химия', 'алгебра', 'геометрия', 'информатика']
                difficult_lessons = sum(1 for lesson in tomorrow_schedule
                                        if any(subject in lesson.subject.lower() for subject in difficult_subjects))

                workload_score = min(10, (total_lessons * 0.5) + (difficult_lessons * 1.5))

                if self.safe_mode:
                    return self._get_workload_recommendation_safe(total_lessons, difficult_lessons, workload_score, [])

                # Используем GigaChat для персонализированных рекомендаций
                schedule_text = "\n".join(
                    [f"{lesson.lesson_number}. {lesson.subject} ({lesson.start_time}-{lesson.end_time})"
                     for lesson in tomorrow_schedule])

                system_prompt = f"""
                Ты - помощник школьника. Проанализируй учебную нагрузку на завтра и дай рекомендации в дружеском тоне.

                Расписание на завтра:
                {schedule_text}

                Всего уроков: {total_lessons}
                Сложных предметов: {difficult_lessons}
                Оценка нагрузки: {workload_score:.1f}/10

                Дай конкретные рекомендации по тайм-менеджменту. Будь supportive и мотивирующим!
                Ответь на русском языке.
                """

                messages = [
                    Messages(role=MessagesRole.SYSTEM, content=system_prompt),
                    Messages(role=MessagesRole.USER, content="Проанализируй мою нагрузку и дай рекомендации")
                ]

                chat = Chat(messages=messages)
                response = self.client.chat(chat)
                return response.choices[0].message.content

        except Exception as e:
            logger.error(f"Ошибка анализа нагрузки: {e}")
            return "❌ Не удалось проанализировать нагрузку."

    def _get_workload_recommendation_safe(self, total_lessons: int, difficult_lessons: int, workload_score: float,
                                          homeworks: list) -> str:
        """Безопасные рекомендации по нагрузке"""
        if workload_score >= 8:
            mood = "🔴 ВЫСОКАЯ НАГРУЗКА"
            advice = "Начни готовиться сегодня вечером. Разбей задания на части по 25 минут с перерывами."
        elif workload_score >= 5:
            mood = "🟡 СРЕДНЯЯ НАГРУЗКА"
            advice = "Планируй время разумно. Начни с самых сложных предметов."
        else:
            mood = "🟢 ЛЁГКИЙ ДЕНЬ"
            advice = "Можно распределить задания равномерно или отдохнуть дополнительно."

        response = f"<b>⚖️ АНАЛИЗ НАГРУЗКИ</b>\n\n"
        response += f"{mood}\n"
        response += f"📊 <b>Уроков:</b> {total_lessons}\n"
        response += f"🎯 <b>Сложных:</b> {difficult_lessons}\n"
        response += f"⚖️ <b>Оценка:</b> {workload_score:.1f}/10\n\n"
        response += f"💡 <b>СОВЕТ:</b> {advice}"

        return response

    async def _process_change_safe(self, message_text: str, user_id: int) -> str:
        """Безопасная обработка замен без GigaChat"""
        return "✅ Сообщение о замене получено. Функция обработки замен временно недоступна."

    def _calculate_time_left(self, end_time: str) -> str:
        """Вычисляет оставшееся время до конца урока"""
        try:
            now = datetime.now()
            end = datetime.strptime(end_time, "%H:%M").replace(
                year=now.year, month=now.month, day=now.day
            )

            if end < now:
                return "Урок закончился"

            time_left = end - now
            minutes = int(time_left.total_seconds() // 60)

            if minutes < 1:
                return "Менее минуты"
            elif minutes == 1:
                return "1 минута"
            elif minutes < 60:
                return f"{minutes} минут"
            else:
                hours = minutes // 60
                mins = minutes % 60
                return f"{hours}ч {mins}м"

        except Exception:
            return "Неизвестно"


# Глобальный экземпляр сервиса
giga_chat_service = GigaChatService()


def init_giga_chat_service():
    """Инициализирует сервис"""
    global giga_chat_service
    giga_chat_service = GigaChatService()
    return giga_chat_service