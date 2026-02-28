"""
Модуль для работы с базой данных SQLite

Содержит функции для инициализации БД, сохранения и получения
планов питания, а также проверки существующих планов.
"""

import json
import sqlite3
from datetime import datetime
from hashlib import md5

from config import logger

DB_NAME = "nutrition_plans.db"


def init_db():
    """
    Инициализирует базу данных, создавая необходимые таблицы

    Создает таблицу plans, если она не существует:
    - id: первичный ключ
    - user_id: идентификатор пользователя Telegram
    - params_hash: хеш параметров пользователя для поиска дубликатов
    - name: имя пользователя
    - age: возраст
    - weight: вес
    - height: рост
    - gender: пол
    - plan: JSON-строка с планом питания на 7 дней
    - created_at: дата и время создания записи
    """
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        """
    CREATE TABLE IF NOT EXISTS plans (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        params_hash TEXT NOT NULL UNIQUE,
        name TEXT NOT NULL,
        age INTEGER NOT NULL,
        weight REAL NOT NULL,
        height REAL NOT NULL,
        gender TEXT NOT NULL,
        plan TEXT NOT NULL,
        created_at TEXT NOT NULL
    )
    """
    )

    conn.commit()
    conn.close()
    logger.info("База данных инициализирована. Таблица plans готова к использованию")


def calculate_params_hash(user_data):
    """
    Создает уникальный хеш на основе параметров пользователя

    Args:
        user_data (dict): Словарь с параметрами пользователя

    Returns:
        str: MD5 хеш строкового представления параметров
    """
    params_str = f"{user_data['age']}_{user_data['weight']}_{user_data['height']}_{user_data['gender']}"
    return md5(params_str.encode()).hexdigest()


def get_existing_plan(user_data):
    """
    Проверяет наличие существующего плана в БД по хешу параметров

    Args:
        user_data (dict): Параметры пользователя

    Returns:
        dict or None: План питания в формате словаря или None, если план не найден
    """
    params_hash = calculate_params_hash(user_data)
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    try:
        cursor.execute("SELECT plan FROM plans WHERE params_hash = ?", (params_hash,))
        result = cursor.fetchone()

        if result:
            logger.info(f"Найден существующий план в БД с хешем {params_hash}")
            return json.loads(result[0])
        return None
    except Exception as e:
        logger.error(f"Ошибка при получении плана из БД: {str(e)}")
        return None
    finally:
        conn.close()


def save_plan(user_id, user_data, plan):
    """
    Сохраняет новый план питания в базу данных

    Args:
        user_id (int): Идентификатор пользователя Telegram
        user_data (dict): Параметры пользователя
        plan (list): План питания на 7 дней

    Returns:
        bool: Успешно ли сохранено
    """
    params_hash = calculate_params_hash(user_data)
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    try:
        cursor.execute(
            """INSERT OR REPLACE INTO plans
               (user_id, params_hash, name, age, weight, height, gender, plan, created_at)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                user_id,
                params_hash,
                user_data["name"],
                user_data["age"],
                user_data["weight"],
                user_data["height"],
                user_data["gender"],
                json.dumps(plan),
                datetime.now().isoformat(),
            ),
        )
        conn.commit()
        logger.info(f"План питания сохранен в БД с хешем {params_hash}")
        return True
    except Exception as e:
        logger.error(f"Ошибка при сохранении плана в БД: {str(e)}")
        return False
    finally:
        conn.close()
