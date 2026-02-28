"""
Модуль создания reply-клавиатур

Содержит функции для генерации клавиатур с выбором пола.
"""

from aiogram.types import KeyboardButton, ReplyKeyboardMarkup


def get_gender_keyboard():
    """
    Создает клавиатуру для выбора пола

    Returns:
        ReplyKeyboardMarkup: Клавиатура с кнопками "Мужской" и "Женский"
    """
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="Мужской"), KeyboardButton(text="Женский")]],
        resize_keyboard=True,
        one_time_keyboard=True,
        input_field_placeholder="Выберите ваш пол",
    )
