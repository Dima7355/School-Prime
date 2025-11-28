import os
from dotenv import load_dotenv
from typing import List

# Загружаем переменные окружения
load_dotenv()


class Config:
    """
    Простая и читаемая конфигурация бота
    """

    # 🔑 Основные настройки
    BOT_TOKEN = os.getenv('BOT_TOKEN')
    DEBUG = os.getenv('DEBUG', 'False') == 'True'

    # 👥 Администраторы - ИСПРАВЛЕННАЯ СТРОКА
    ADMIN_IDS_STR = os.getenv('ADMIN_IDS', '')
    ADMIN_IDS = list(map(int, ADMIN_IDS_STR.split(','))) if ADMIN_IDS_STR else []

    # 🗄️ База данных
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite+aiosqlite:///school_bot.db')

    # 🔑 API ключи
    GIGACHAT_API_KEY = os.getenv('GIGACHAT_API_KEY')
    GOOGLE_CALENDAR_CREDENTIALS = os.getenv('GOOGLE_CALENDAR_CREDENTIALS')

    @classmethod
    def validate(cls) -> bool:
        """
        Проверяет обязательные настройки
        """
        if not cls.BOT_TOKEN:
            print("❌ КРИТИЧЕСКАЯ ОШИБКА: BOT_TOKEN не найден в .env файле")
            return False

        if not cls.ADMIN_IDS:
            print("⚠️  ПРЕДУПРЕЖДЕНИЕ: ADMIN_IDS не указаны - админские функции отключены")

        if not cls.GIGACHAT_API_KEY:
            print("⚠️  ПРЕДУПРЕЖДЕНИЕ: GIGACHAT_API_KEY не найден - AI функции отключены")

        return True

    @classmethod
    def print_info(cls):
        """
        Выводит информацию о конфигурации
        """
        print("🎯 КОНФИГУРАЦИЯ ШКОЛЬНОГО ПОМОЩНИКА")
        print("─" * 40)
        bot_status = "✅ Установлен" if cls.BOT_TOKEN else "❌ Отсутствует"
        admin_status = f"✅ {len(cls.ADMIN_IDS)} чел." if cls.ADMIN_IDS else "❌ Не указаны"
        giga_status = "✅ Установлен" if cls.GIGACHAT_API_KEY else "❌ Отсутствует"

        print(f"🤖 Токен бота:    {bot_status}")
        print(f"👥 Администраторы: {admin_status}")
        print(f"🧠 GigaChat API:  {giga_status}")
        print(f"🐛 Режим отладки: {'✅ Включен' if cls.DEBUG else '❌ Выключен'}")
        print(f"🗄️  База данных:   {cls.DATABASE_URL}")
        print("─" * 40)


# Создаем экземпляр конфигурации
сonfiguration = Config()

# Автоматическая проверка при импорте
if __name__ == "__main__":
    сonfiguration.print_info()
    print("\n🔍 Результат проверки:", "✅ Успешно" if сonfiguration.validate() else "❌ Есть ошибки")

