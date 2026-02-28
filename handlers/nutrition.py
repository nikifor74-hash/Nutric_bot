"""
Обработчик сбора данных и генерации плана питания

Содержит логику FSM для последовательного сбора данных пользователя,
валидации введенных значений и генерации плана питания.
"""

from aiogram import F, Router
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from config import logger
from giga_api import generate_nutrition_plan
from keyboards.inline import get_day_navigation_keyboard
from keyboards.reply import get_gender_keyboard
from utils.kbju_calculator import calculate_daily_calories, calculate_macronutrients
from utils.validators import validate_age, validate_height, validate_weight

router = Router(name="nutrition_handlers")


class NutritionForm(StatesGroup):
    """Группа состояний для процесса сбора данных пользователя"""

    name = State()  # Имя пользователя
    age = State()  # Возраст
    weight = State()  # Вес
    height = State()  # Рост
    gender = State()  # Пол


@router.message(NutritionForm.age)
async def process_age(message: Message, state: FSMContext):
    """
    Обработчик ввода возраста

    Проверяет корректность возраста и запрашивает вес.

    Args:
        message (Message): Объект входящего сообщения
        state (FSMContext): Контекст конечного автомата
    """
    if not validate_age(message.text):
        await message.answer(
            "❌ Возраст должен быть числом от 1 до 120.\n\n"
            "Пожалуйста, введите корректный возраст:"
        )
        return

    await state.update_data(age=int(message.text))
    await state.set_state(NutritionForm.weight)
    await message.answer(
        "Отлично! Теперь укажите ваш вес в килограммах (например: 70.5):"
    )


@router.message(NutritionForm.weight)
async def process_weight(message: Message, state: FSMContext):
    """
    Обработчик ввода веса

    Проверяет корректность веса и запрашивает рост.

    Args:
        message (Message): Объект входящего сообщения
        state (FSMContext): Контекст конечного автомата
    """
    if not validate_weight(message.text):
        await message.answer(
            "❌ Вес должен быть числом от 30 до 300 кг.\n\n"
            "Пожалуйста, введите корректный вес:"
        )
        return

    await state.update_data(weight=float(message.text))
    await state.set_state(NutritionForm.height)
    await message.answer(
        "Хорошо! Теперь укажите ваш рост в сантиметрах (например: 175):"
    )


@router.message(NutritionForm.height)
async def process_height(message: Message, state: FSMContext):
    """
    Обработчик ввода роста

    Проверяет корректность роста и запрашивает пол.

    Args:
        message (Message): Объект входящего сообщения
        state (FSMContext): Контекст конечного автомата
    """
    if not validate_height(message.text):
        await message.answer(
            "❌ Рост должен быть числом от 50 до 250 см.\n\n"
            "Пожалуйста, введите корректный рост:"
        )
        return

    await state.update_data(height=float(message.text))
    await state.set_state(NutritionForm.gender)
    await message.answer(
        "Почти готово! Выберите ваш пол:", reply_markup=get_gender_keyboard()
    )


@router.message(NutritionForm.gender, F.text.in_(["Мужской", "Женский"]))
async def process_gender(message: Message, state: FSMContext):
    """
    Обработчик выбора пола

    Сохраняет пол и запускает генерацию плана питания.

    Args:
        message (Message): Объект входящего сообщения
        state (FSMContext): Контекст конечного автомата
    """
    await state.update_data(gender=message.text)
    user_data = await state.get_data()

    # Рассчитываем рекомендуемые нормы КБЖУ
    daily_calories = calculate_daily_calories(
        user_data["age"], user_data["weight"], user_data["height"], user_data["gender"]
    )
    macronutrients = calculate_macronutrients(daily_calories)

    # Отправляем расчет КБЖУ отдельным сообщением
    kbju_message = (
        "📊 Вот ваши рекомендуемые ежедневные нормы:\n\n"
        f"🔥 Калории: {macronutrients['calories']} ккал\n"
        f"🍗 Белки: {macronutrients['proteins']} г\n"
        f"🥑 Жиры: {macronutrients['fats']} г\n"
        f"🍠 Углеводы: {macronutrients['carbs']} г\n\n"
        "Эти значения рассчитаны индивидуально для вас и будут "
        "учтены при составлении плана питания."
    )
    await message.answer(kbju_message)

    # Показываем индикатор загрузки
    processing_msg = await message.answer(
        "⏳ Генерируем ваш персональный план питания..."
    )

    try:
        # Генерируем план питания через GigaChat
        plan_data = generate_nutrition_plan(user_data, message.from_user.id)

        # Сохраняем план в состояние
        await state.update_data(nutrition_plan=plan_data, current_day=0)

        # Показываем первый день плана
        await show_day(message, state)

        # Удаляем сообщение о загрузке
        await processing_msg.delete()

    except Exception:
        logger.exception("Ошибка при генерации плана питания")
        await processing_msg.edit_text(
            "❌ Произошла ошибка при генерации плана питания.\n\n"
            "Попробуйте позже или свяжитесь с администратором."
        )


async def show_day(message: Message, state: FSMContext):
    """
    Отображает текущий день плана питания

    Args:
        message (Message): Объект входящего сообщения
        state (FSMContext): Контекст конечного автомата
    """
    data = await state.get_data()
    current_day = data["current_day"]
    plan_data = data["nutrition_plan"]
    day_data = plan_data["days"][current_day]

    # Формируем сообщение с планом на день
    day_message = (
        f"🗓 <b>День {current_day + 1}</b>\n\n"
        f"🍽 <b>Завтрак</b>\n{day_data['meals'][0]['description']}\n"
        f"КБЖУ: {day_data['meals'][0]['calories']} ккал | "
        f"Б: {day_data['meals'][0]['proteins']}г | "
        f"Ж: {day_data['meals'][0]['fats']}г | "
        f"У: {day_data['meals'][0]['carbs']}г\n\n"
        f"🍽 <b>Второй завтрак</b>\n{day_data['meals'][1]['description']}\n"
        f"КБЖУ: {day_data['meals'][1]['calories']} ккал | "
        f"Б: {day_data['meals'][1]['proteins']}г | "
        f"Ж: {day_data['meals'][1]['fats']}г | "
        f"У: {day_data['meals'][1]['carbs']}г\n\n"
        f"🍽 <b>Обед</b>\n{day_data['meals'][2]['description']}\n"
        f"КБЖУ: {day_data['meals'][2]['calories']} ккал | "
        f"Б: {day_data['meals'][2]['proteins']}г | "
        f"Ж: {day_data['meals'][2]['fats']}г | "
        f"У: {day_data['meals'][2]['carbs']}г\n\n"
        f"🍽 <b>Полдник</b>\n{day_data['meals'][3]['description']}\n"
        f"КБЖУ: {day_data['meals'][3]['calories']} ккал | "
        f"Б: {day_data['meals'][3]['proteins']}г | "
        f"Ж: {day_data['meals'][3]['fats']}г | "
        f"У: {day_data['meals'][3]['carbs']}г\n\n"
        f"🍽 <b>Ужин</b>\n{day_data['meals'][4]['description']}\n"
        f"КБЖУ: {day_data['meals'][4]['calories']} ккал | "
        f"Б: {day_data['meals'][4]['proteins']}г | "
        f"Ж: {day_data['meals'][4]['fats']}г | "
        f"У: {day_data['meals'][4]['carbs']}г\n\n"
        f"📊 <b>Итого за день</b>\n"
        f"Калории: {day_data['total']['calories']} ккал\n"
        f"Белки: {day_data['total']['proteins']} г\n"
        f"Жиры: {day_data['total']['fats']} г\n"
        f"Углеводы: {day_data['total']['carbs']} г"
    )

    # Отправляем сообщение с клавиатурой навигации
    await message.answer(
        day_message,
        reply_markup=get_day_navigation_keyboard(current_day),
        parse_mode="HTML",
    )


@router.callback_query(F.data.startswith("nav_"))
async def navigate_days(callback: CallbackQuery, state: FSMContext):
    """
    Обработчик навигации по дням плана

    Args:
        callback (CallbackQuery): Объект callback-запроса
        state (FSMContext): Контекст конечного автомата
    """
    action, current_day_str = callback.data.split("_")[1], callback.data.split("_")[2]
    current_day = int(current_day_str)

    # Определяем новую позицию
    new_day = current_day - 1 if action == "prev" else current_day + 1

    # Обновляем состояние
    await state.update_data(current_day=new_day)

    # Показываем новый день
    await show_day(callback.message, state)

    # Подтверждаем обработку callback
    await callback.answer()


@router.callback_query(F.data.startswith("save_plan_"))
async def save_plan(callback: CallbackQuery, state: FSMContext):
    """
    Обработчик сохранения плана

    Args:
        callback (CallbackQuery): Объект callback-запроса
        state (FSMContext): Контекст конечного автомата
    """
    data = await state.get_data()
    current_day = data["current_day"]

    # Здесь должна быть логика сохранения плана для пользователя
    # В реальном приложении это могло бы сохраняться в отдельную таблицу

    await callback.answer(
        f"❤️ День {current_day + 1} добавлен в избранное!", show_alert=True
    )
