import asyncio
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command

# Настройка логирования
logging.basicConfig(level=logging.INFO)


async def simple_bot():
    # Используйте тестовый токен напрямую для проверки
    BOT_TOKEN = "8418552941:AAFq3WAff-ID4fdInExfoOck1BcZpxZHlCA"  # Вставьте ваш токен

    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()

    @dp.message(Command("start"))
    async def start(message: types.Message):
        print(f"✅ Команда /start получена от {message.from_user.id}")
        await message.answer("🎉 Простой бот работает!")
        return "✅ Сообщение отправлено"

    @dp.message()
    async def echo(message: types.Message):
        await message.answer(f"Вы сказали: {message.text}")
        return f"📝 Эхо: {message.text}"

    print("🚀 Запускаем простого бота...")
    try:
        await dp.start_polling(bot)
    except Exception as e:
        print(f"❌ Ошибка: {e}")
    finally:
        await bot.session.close()


if __name__ == "__main__":
    asyncio.run(simple_bot())