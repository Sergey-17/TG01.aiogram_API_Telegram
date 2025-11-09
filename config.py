import os
from dotenv import load_dotenv

load_dotenv()

# Загрузка BOT_TOKEN из переменных окружения
BOT_TOKEN = os.getenv('BOT_TOKEN')

if not BOT_TOKEN:
    raise ValueError(
        "BOT_TOKEN не найден! Пожалуйста, создайте файл .env и добавьте в него:\n"
        "BOT_TOKEN=ваш_токен_бота\n\n"
        "Получить токен можно у @BotFather в Telegram"
    )
