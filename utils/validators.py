"""
Модуль валидации пользовательских данных

Содержит функции для проверки корректности введенных пользователем данных.
"""


def validate_name(name):
    """
    Проверяет корректность имени

    Args:
        name (str): Имя пользователя

    Returns:
        bool: True, если имя корректно
    """
    return bool(name) and len(name) >= 2 and len(name) <= 50


def validate_age(age_str):
    """
    Проверяет корректность возраста

    Args:
        age_str (str): Возраст в строковом формате

    Returns:
        bool: True, если возраст в допустимом диапазоне
    """
    try:
        age = int(age_str)
        return 1 <= age <= 120
    except (ValueError, TypeError):
        return False


def validate_weight(weight_str):
    """
    Проверяет корректность веса

    Args:
        weight_str (str): Вес в строковом формате

    Returns:
        bool: True, если вес в допустимом диапазоне (30-300 кг)
    """
    try:
        weight = float(weight_str)
        return 30 <= weight <= 300
    except (ValueError, TypeError):
        return False


def validate_height(height_str):
    """
    Проверяет корректность роста

    Args:
        height_str (str): Рост в строковом формате

    Returns:
        bool: True, если рост в допустимом диапазоне (50-250 см)
    """
    try:
        height = float(height_str)
        return 50 <= height <= 250
    except (ValueError, TypeError):
        return False
