"""
Обработчик команды /start

Инициирует процесс сбора данных пользователя для составления плана питания.
"""

from aiogram import Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from handlers.nutrition import NutritionForm
from utils.validators import validate_name

router = Router(name="start_handlers")


@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext):
    """
    Обработчик команды /start

    Сбрасывает текущее состояние и запрашивает имя пользователя.

    Args:
        message (Message): Объект входящего сообщения
        state (FSMContext): Контекст конечного автомата
    """
    await state.clear()
    await state.set_state(NutritionForm.name)
    await message.answer(
        "👋 Добро пожаловать в бота «Нутрициолог»!\n\n"
        "Я помогу вам составить персональный план питания на 7 дней. "
        "Для этого мне понадобятся некоторые данные о вас.\n\n"
        "Пожалуйста, укажите ваше имя:"
    )


@router.message(NutritionForm.name)
async def process_name(message: Message, state: FSMContext):
    """
    Обработчик ввода имени

    Проверяет корректность имени и запрашивает возраст.

    Args:
        message (Message): Объект входящего сообщения
        state (FSMContext): Контекст конечного автомата
    """
    if not validate_name(message.text):
        await message.answer(
            "❌ Имя должно содержать от 2 до 50 символов.\n\n"
            "Пожалуйста, введите корректное имя:"
        )
        return

    await state.update_data(name=message.text)
    await state.set_state(NutritionForm.age)
    await message.answer(
        f"Приятно познакомиться, {message.text}!\n\n"
        "Теперь укажите ваш возраст (в годах):"
    )
