import asyncio
import logging
from aiogram import Bot, Dispatcher

from сonfiguration import сonfiguration
from app.database.database import db
from app.services.giga_chat import GigaChatService
from app.utils.formatter import formatter

# Импорты обработчиков
from app.handlers.start import router as start_router
from app.handlers.schedule import router as schedule_router
from app.handlers.calendar import router as calendar_router
from app.handlers.giga_chat import router as giga_chat_router
from app.handlers.admin import router as admin_router
from app.handlers.role_selection import router as role_router
from app.handlers.teacher import router as teacher_router

async def main():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
    )

    # Проверка конфигурации
    try:
        if not сonfiguration.BOT_TOKEN:
            raise ValueError("BOT_TOKEN не найден в .env файле!")
        if not сonfiguration.GIGACHAT_API_KEY:
            print("⚠️  GIGACHAT_API_KEY не найден, AI-функции отключены")
    except ValueError as e:
        logging.error(f"❌ Ошибка конфигурации: {e}")
        return

    # Инициализация базы данных
    await db.create_tables()
    print("✅ База данных инициализирована")

    bot = Bot(token=сonfiguration.BOT_TOKEN)
    dp = Dispatcher()

    # Регистрация роутеров
    dp.include_router(start_router)
    dp.include_router(schedule_router)
    dp.include_router(calendar_router)
    dp.include_router(giga_chat_router)
    dp.include_router(admin_router)
    dp.include_router(role_router)
    dp.include_router(teacher_router)

    print("🎓 Школьный помощник AI запускается...")
    print(f"👥 Администраторы: {сonfiguration.ADMIN_IDS}")

    try:
        await dp.start_polling(bot)
    except Exception as e:
        logging.error(f"❌ Ошибка при работе бота: {e}")
    finally:
        await bot.session.close()





if __name__ == "__main__":
    asyncio.run(main())


# import asyncio
# import logging
# from aiogram import Bot, Dispatcher
# from aiogram.client.default import DefaultBotProperties
# from aiogram.enums import ParseMode
#
# from app.database.database import create_db, async_session_maker
# from app.services.giga_chat import init_giga_chat_service
#
# # Импорт обработчиков
# from app.handlers.start import router as start_router
# from app.handlers.schedule import router as schedule_router
# from app.handlers.changes import router as changes_router
# from app.handlers.workload import router as workload_router
#
# # Настройка логирования
# logging.basicConfig(level=logging.INFO)
# logger = logging.getLogger(__name__)
#
#
# async def main():
#     # Инициализация базы данных
#     await create_db()
#
#     # Инициализация GigaChat сервиса
#     giga_chat_service = init_giga_chat_service(async_session_maker)
#
#     # Инициализация бота
#     bot = Bot(
#         token="YOUR_BOT_TOKEN_HERE",
#         default=DefaultBotProperties(parse_mode=ParseMode.HTML)
#     )
#     dp = Dispatcher()
#
#     # Регистрация роутеров
#     dp.include_router(start_router)
#     dp.include_router(schedule_router)
#     dp.include_router(changes_router)
#     dp.include_router(workload_router)
#
#     logger.info("🚀 Бот запущен!")
#
#     try:
#         await dp.start_polling(bot)
#     except Exception as e:
#         logger.error(f"Ошибка запуска бота: {e}")
#     finally:
#         await bot.session.close()
#
#
# if __name__ == "__main__":
#     asyncio.run(main())