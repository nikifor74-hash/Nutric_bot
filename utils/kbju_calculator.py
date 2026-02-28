"""
Модуль расчета КБЖУ

Содержит функции для расчета рекомендуемой суточной нормы калорий
и макронутриентов на основе данных пользователя.
"""


def calculate_daily_calories(age, weight, height, gender):
    """
    Рассчитывает базовую суточную норму калорий по формуле Миффлина-Сан Жеора

    Args:
        age (int): Возраст в годах
        weight (float): Вес в кг
        height (float): Рост в см
        gender (str): Пол ('Мужской' или 'Женский')

    Returns:
        float: Рекомендуемое количество калорий в день
    """
    if gender == "Мужской":
        bmr = 10 * weight + 6.25 * height - 5 * age + 5
    else:  # Женский
        bmr = 10 * weight + 6.25 * height - 5 * age - 161

    # Учет уровня активности (умеренная активность)
    activity_factor = 1.375
    return round(bmr * activity_factor)


def calculate_macronutrients(calories):
    """
    Рассчитывает рекомендуемое распределение КБЖУ

    Args:
        calories (float): Общее количество калорий

    Returns:
        dict: Словарь с рекомендуемыми значениями БЖУ в граммах
    """
    # Стандартное распределение: 30% белки, 25% жиры, 45% углеводы
    protein_calories = calories * 0.3
    fat_calories = calories * 0.25
    carb_calories = calories * 0.45

    # Перевод калорий в граммы (1г белка = 4 ккал, 1г жира = 9 ккал, 1г углеводов = 4 ккал)
    proteins = round(protein_calories / 4)
    fats = round(fat_calories / 9)
    carbs = round(carb_calories / 4)

    return {
        "proteins": proteins,
        "fats": fats,
        "carbs": carbs,
        "calories": round(calories),
    }
