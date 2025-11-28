from сonfiguration import сonfiguration

print("🔧 Тест конфигурации:")
print(f"BOT_TOKEN: {'✅' if сonfiguration.BOT_TOKEN else '❌'}")
print(f"ADMIN_IDS: {сonfiguration.ADMIN_IDS}")
print(f"Кол-во админов: {len(сonfiguration.ADMIN_IDS)}")
print(f"DEBUG: {сonfiguration.DEBUG}")