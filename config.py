"""
Конфигурационный модуль для бота "Нутрициолог"

Загружает переменные окружения и настраивает логирование.
Содержит основные параметры подключения к Telegram и GigaChat API.
"""

import logging
import os

from dotenv import load_dotenv

# Загружаем переменные окружения из файла .env
load_dotenv()

# Проверка наличия обязательных переменных окружения
required_vars = ["BOT_TOKEN", "GIGA_API_KEY", "CERT_PATH"]
for var in required_vars:
    if not os.getenv(var):
        raise EnvironmentError(f"Отсутствует обязательная переменная окружения: {var}")

# Проверка существования файла сертификата
cert_path = os.getenv("CERT_PATH")
if not os.path.exists(cert_path):
    raise FileNotFoundError(f"Файл сертификата не найден: {cert_path}")

# Получение значений переменных окружения
BOT_TOKEN = os.getenv("BOT_TOKEN")
GIGA_API_KEY = os.getenv("GIGA_API_KEY")
CERT_PATH = cert_path

# Настройка логгера
logger = logging.getLogger("nutriciolog_bot")
logger.setLevel(logging.INFO)

# Формат сообщений лога
formatter = logging.Formatter(
    "%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s"
)

# Обработчик для записи в файл
file_handler = logging.FileHandler("bot.log")
file_handler.setFormatter(formatter)
file_handler.setLevel(logging.INFO)

# Обработчик для вывода в консоль
console_handler = logging.StreamHandler()
console_handler.setFormatter(formatter)
console_handler.setLevel(logging.INFO)

# Добавляем обработчики к логгеру
logger.addHandler(file_handler)
logger.addHandler(console_handler)

logger.info("Конфигурация бота успешно загружена")
