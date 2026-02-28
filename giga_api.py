import json
import re

from gigachat import GigaChat

from config import CERT_PATH, GIGA_API_KEY, logger
from database import get_existing_plan, save_plan

# Системный промт (остаётся тот же, с экранированными {{ }} в JSON)
SYSTEM_PROMPT = """Ты — профессиональный нутрициолог и диетолог с 15-летним стажем работы.
Твоя задача — составить сбалансированный семидневный рацион питания на основе данных пользователя.

Данные пользователя:
- Возраст: {age} лет
- Вес: {weight} кг
- Рост: {height} см
- Пол: {gender}

Требования к ответу:
1. Составь план питания на 7 дней, учитывая энергетические потребности пользователя
2. Для каждого дня укажи:
   - Завтрак (с указанием КБЖУ)
   - Второй завтрак (с указанием КБЖУ)
   - Обед (с указанием КБЖУ)
   - Полдник (с указанием КБЖУ)
   - Ужин (с указанием КБЖУ)
   - Общее количество калорий за день
   - Общее КБЖУ за день
3. Укажи общие рекомендации по плану питания
4. Формат ответа должен строго соответствовать JSON структуре ниже

Формат JSON ответа:
{{
  "overview": "Краткое описание плана питания",
  "daily_calories": "Рекомендуемое количество калорий в день",
  "days": [
    {{
      "day_number": 1,
      "meals": [
        {{"name": "Завтрак", "description": "...", "calories": "...", "proteins": "...", "fats": "...", "carbs": "..."}},
        {{"name": "Второй завтрак", "description": "...", "calories": "...", "proteins": "...", "fats": "...", "carbs": "..."}},
        {{"name": "Обед", "description": "...", "calories": "...", "proteins": "...", "fats": "...", "carbs": "..."}},
        {{"name": "Полдник", "description": "...", "calories": "...", "proteins": "...", "fats": "...", "carbs": "..."}},
        {{"name": "Ужин", "description": "...", "calories": "...", "proteins": "...", "fats": "...", "carbs": "..."}}
      ],
      "total": {{
        "calories": "...",
        "proteins": "...",
        "fats": "...",
        "carbs": "..."
      }}
    }}
    // ... повторить для 7 дней
  ]
}}

ВАЖНО:
- Не добавляй никаких дополнительных полей или пояснений
- Все числовые значения должны быть в правильном формате
- Если не можешь определить точное значение, используй приблизительные расчеты
- Сохраняй баланс белков, жиров и углеводов согласно нормам ВОЗ
"""


def extract_json_from_text(text):
    """
    Извлекает и исправляет JSON из текста, сгенерированного LLM.

    Пытается найти самую длинную валидную JSON-структуру.
    """
    # Находим текст между первой { и последней }
    match = re.search(r"\{[\s\S]*\}", text)
    if not match:
        return None

    json_str = match.group()

    # Удаляем строки комментариев вроде "// ..."
    json_str = re.sub(r"//.*?\n", "\n", json_str)

    # Пытаемся парсить, постепенно "откусывая" проблемные части
    while json_str:
        try:
            return json.loads(json_str)
        except json.JSONDecodeError as e:
            # Обрезаем с конца до последней запятой или скобки
            json_str = json_str[: e.pos]
            json_str = re.sub(r"[\{\}\[\]\,]+$|[\s\,]+$", "", json_str) + "}"

    return None


def generate_nutrition_plan(user_data, user_id):
    """
    Генерирует план питания с использованием GigaChat API
    """
    existing_plan = get_existing_plan(user_data)
    if existing_plan:
        logger.info("Используем существующий план из базы данных")
        return existing_plan

    logger.info("Генерируем новый план питания через GigaChat API")

    prompt = SYSTEM_PROMPT.format(
        age=user_data["age"],
        weight=user_data["weight"],
        height=user_data["height"],
        gender=user_data["gender"],
    )

    try:
        client = GigaChat(
            credentials=GIGA_API_KEY,
            ca_bundle=CERT_PATH,
            verify_ssl_certs=False,
            scope="GIGACHAT_API_PERS",
        )

        response = client.chat(prompt)
        content = response.choices[0].message.content.strip()

        logger.info(f"GigaChat вернул ответ:\n{content}")

        # Пробуем извлечь и распарсить JSON
        plan_data = extract_json_from_text(content)

        if plan_data is None:
            logger.error("Не удалось извлечь валидный JSON из ответа GigaChat")
            raise ValueError("GigaChat вернул некорректный JSON")

        logger.info("План питания успешно извлечён и распарсен")
        save_plan(user_id, user_data, plan_data)
        return plan_data

    except Exception as e:
        logger.exception(f"Ошибка при работе с GigaChat API: {str(e)}")
        raise RuntimeError(f"Не удалось сгенерировать план питания: {str(e)}") from e
