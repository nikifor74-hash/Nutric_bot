"""
Главный модуль запуска бота "Нутрициолог"

Инициализирует бота, настраивает обработчики и запускает polling.
"""

import asyncio

from aiogram import Bot, Dispatcher

from config import BOT_TOKEN, logger
from database import init_db
from handlers import nutrition, start


async def main():
    """Основная асинхронная функция запуска бота"""
    # Инициализируем базу данных
    init_db()

    # Создаем объекты бота и диспетчера
    bot = Bot(token=BOT_TOKEN)
    dp = Dispatcher()

    # Подключаем роутеры
    dp.include_router(start.router)
    dp.include_router(nutrition.router)

    logger.info("Бот запущен и готов к работе")

    # Запускаем polling
    await dp.start_polling(bot)


if __name__ == "__main__":
    # Настраиваем asyncio для корректной работы
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Бот остановлен вручную")
    except Exception as e:
        logger.exception(f"Критическая ошибка при запуске бота: {str(e)}")
