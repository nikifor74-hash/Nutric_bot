"""
Модуль создания инлайн-клавиатур

Содержит функции для генерации клавиатур навигации по дням плана питания.
"""

# keyboards/inline.py

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup


def get_day_navigation_keyboard(current_day, total_days=7):
    """
    Создает клавиатуру навигации по дням

    Args:
        current_day (int): Текущий отображаемый день (0-6)
        total_days (int): Общее количество дней (по умолчанию 7)

    Returns:
        InlineKeyboardMarkup: Инлайн-клавиатура с кнопками навигации
    """
    buttons = []

    # Кнопка "Назад" (активна не для первого дня)
    if current_day > 0:
        buttons.append(
            InlineKeyboardButton(
                text="⬅️ Предыдущий день", callback_data=f"nav_prev_{current_day}"
            )
        )

    # Индикатор текущего дня
    buttons.append(
        InlineKeyboardButton(
            text=f"День {current_day + 1} из {total_days}", callback_data="ignore"
        )
    )

    # Кнопка "Вперед" (активна не для последнего дня)
    if current_day < total_days - 1:
        buttons.append(
            InlineKeyboardButton(
                text="Следующий день ➡️", callback_data=f"nav_next_{current_day}"
            )
        )

    # Формируем клавиатуру: каждая строка — отдельный список
    keyboard = []

    # Первая строка: только навигация
    nav_row = []
    if current_day > 0:
        nav_row.append(buttons[0])
    nav_row.append(buttons[1])  # индикатор дня
    if current_day < total_days - 1 and len(buttons) > 2:
        nav_row.append(buttons[2])
    keyboard.append(nav_row)

    # Вторая строка: кнопка "Сохранить"
    save_button = InlineKeyboardButton(
        text="❤️ Сохранить этот план", callback_data=f"save_plan_{current_day}"
    )
    keyboard.append([save_button])  # всегда как отдельная строка

    return InlineKeyboardMarkup(inline_keyboard=keyboard)
