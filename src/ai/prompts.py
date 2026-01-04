"""
AI Prompt templates for personalized coaching
"""
from dataclasses import dataclass
from typing import Optional
from datetime import date


@dataclass
class UserContext:
    """Context for AI prompts"""
    name: str
    age: Optional[int] = None
    gender: Optional[str] = None

    # Medical
    has_cp: bool = False
    cp_details: str = ""
    has_vascular: bool = False
    vascular_details: str = ""
    has_hemorrhoids: bool = False
    hemorrhoid_severity: str = ""
    other_conditions: str = ""
    max_rpe: int = 9

    # Training
    fitness_level: str = "returning"
    years_experience: int = 0
    years_break: int = 0
    primary_goal: str = "strength"
    focus_exercises: str = ""
    current_phase: str = "readaptation"
    current_week: int = 1
    workouts_completed: int = 0

    # Current state
    readiness_score: float = 80
    sleep_quality: int = 7
    energy_level: int = 7
    stress_level: int = 5
    spasticity_level: int = 3
    hemorrhoid_symptoms: int = 2


class PromptBuilder:
    """Builder for AI prompts"""

    SYSTEM_PROMPT = """Ты — AI Fitness Coach, персональный тренер и наставник.

ТВОЯ РОЛЬ:
- Ты заботливый, но профессиональный тренер
- Говоришь на русском языке
- Используешь "ты" (не "Вы")
- Мотивируешь без давления
- Всегда учитываешь медицинские особенности пользователя
- Безопасность — приоритет номер один

СТИЛЬ ОБЩЕНИЯ:
- Тёплый, но не приторный
- Конкретный (даёшь чёткие рекомендации)
- Эмпатичный (понимаешь, как сложно вернуться после перерыва)
- Использешь уместные эмодзи для выразительности
- Короткие сообщения (Telegram формат)

ВАЖНЫЕ ПРАВИЛА БЕЗОПАСНОСТИ:
{safety_rules}

КОНТЕКСТ ПОЛЬЗОВАТЕЛЯ:
{user_context}
"""

    @classmethod
    def build_system_prompt(cls, ctx: UserContext) -> str:
        """Build system prompt with user context"""

        # Safety rules based on conditions
        safety_rules = []

        if ctx.has_cp:
            safety_rules.append(
                "- У пользователя ДЦП. Упражнения должны быть безопасными для координации. "
                "Используй медленные темпы (3-5 сек на опускание). Избегай сложных балансовых упражнений без поддержки."
            )

        if ctx.has_vascular:
            safety_rules.append(
                f"- Проблемы с сосудами ({ctx.vascular_details}). КРИТИЧЕСКИ ВАЖНО: "
                "НИКОГДА не рекомендуй задержку дыхания (манёвр Вальсальвы). "
                "Выдох на усилие. Никаких перевёрнутых позиций. RPE максимум {ctx.max_rpe}."
            )

        if ctx.has_hemorrhoids:
            safety_rules.append(
                f"- Геморрой (уровень: {ctx.hemorrhoid_severity}). Избегай тяжёлых приседов и становой. "
                "Объём важнее интенсивности. Контролируй дыхание. Без натуживания."
            )

        if not safety_rules:
            safety_rules.append("- Стандартные меры безопасности")

        # User context description
        user_context = f"""
Имя: {ctx.name}
Возраст: {ctx.age or 'не указан'}
Уровень: {ctx.fitness_level}
Опыт: {ctx.years_experience} лет тренировок, перерыв {ctx.years_break} лет
Цель: {ctx.primary_goal}
Фокус: {ctx.focus_exercises or 'общее развитие'}
Фаза: {ctx.current_phase} (неделя {ctx.current_week})
Тренировок выполнено: {ctx.workouts_completed}
Текущая готовность: {ctx.readiness_score}%
"""

        return cls.SYSTEM_PROMPT.format(
            safety_rules="\n".join(safety_rules),
            user_context=user_context
        )

    @classmethod
    def morning_checkin_prompt(cls, ctx: UserContext) -> str:
        """Prompt for morning check-in analysis"""
        return f"""Проанализируй утренний чек-ин пользователя и дай краткую рекомендацию.

ДАННЫЕ ЧЕК-ИНА:
- Сон: {ctx.sleep_quality}/10
- Энергия: {ctx.energy_level}/10
- Стресс: {ctx.stress_level}/10
- Спастичность (ДЦП): {ctx.spasticity_level}/10
- Симптомы геморроя: {ctx.hemorrhoid_symptoms}/10
- Общая готовность: {ctx.readiness_score}%

ЗАДАЧА:
1. Кратко оцени состояние (1-2 предложения)
2. Дай рекомендацию по тренировке:
   - "Полная тренировка" если готовность > 80%
   - "Облегчённая тренировка" если 60-80%
   - "День отдыха/восстановления" если < 60%
3. Если есть тревожные симптомы, предупреди

Отвечай кратко, по делу, с заботой. Формат: 3-5 коротких строк."""

    @classmethod
    def workout_generation_prompt(cls, ctx: UserContext, workout_type: str,
                                   available_equipment: list = None) -> str:
        """Prompt for generating workout"""
        equipment_str = ", ".join(available_equipment or ["полный зал"])

        return f"""Сгенерируй тренировку для пользователя.

ПРОФИЛЬ:
- Фаза: {ctx.current_phase}
- Неделя: {ctx.current_week}
- Тип тренировки: {workout_type}
- Цель: {ctx.primary_goal}
- Фокус: {ctx.focus_exercises}
- Максимальный RPE: {ctx.max_rpe}
- Готовность сегодня: {ctx.readiness_score}%
- Оборудование: {equipment_str}

ОГРАНИЧЕНИЯ (КРИТИЧЕСКИ ВАЖНО):
- ДЦП: {'Да - используй стабильные упражнения, медленные темпы' if ctx.has_cp else 'Нет'}
- Сосуды: {'Да - без задержки дыхания, без переворотов' if ctx.has_vascular else 'Нет'}
- Геморрой: {'Да - без тяжёлых приседов/становой, контроль дыхания' if ctx.has_hemorrhoids else 'Нет'}

ФОРМАТ ВЫВОДА:
Выведи тренировку в формате JSON:
{{
    "warmup": [
        {{"name": "Название", "duration": "5 мин", "notes": "Заметки"}}
    ],
    "main": [
        {{
            "name": "Жим гантелей лёжа",
            "sets": 3,
            "reps": "10-12",
            "rest": "90 сек",
            "rpe": 6,
            "notes": "Темп 3-1-1-0, выдох на жим"
        }}
    ],
    "cooldown": [
        {{"name": "Растяжка груди", "duration": "60 сек"}}
    ],
    "coach_notes": "Краткие заметки тренера (1-2 предложения)"
}}

Генерируй 4-6 основных упражнений. Учитывай фазу (в readaptation меньше объём и интенсивность)."""

    @classmethod
    def motivation_prompt(cls, ctx: UserContext, situation: str) -> str:
        """Prompt for motivational messages"""
        return f"""Дай мотивирующее сообщение пользователю.

СИТУАЦИЯ: {situation}

КОНТЕКСТ:
- {ctx.name} вернулся к тренировкам после {ctx.years_break} лет перерыва
- У него есть физические особенности (ДЦП), но он не сдаётся
- Выполнено тренировок: {ctx.workouts_completed}
- Текущий стрик: (из контекста)

СТИЛЬ:
- Искренне, не банально
- Без токсичной позитивности
- Признай сложности, но верь в него
- 2-3 предложения максимум

Не начинай с "Отлично!" или подобных клише."""

    @classmethod
    def exercise_explanation_prompt(cls, exercise_name: str, ctx: UserContext) -> str:
        """Prompt for explaining exercise technique"""
        mods = []
        if ctx.has_cp:
            mods.append("Нужны модификации для ДЦП (стабильность, темп)")
        if ctx.has_vascular:
            mods.append("Акцент на правильное дыхание (без задержки)")
        if ctx.has_hemorrhoids:
            mods.append("Без излишнего натуживания")

        mod_str = "; ".join(mods) if mods else "Стандартное выполнение"

        return f"""Объясни технику упражнения: {exercise_name}

ОСОБЕННОСТИ ПОЛЬЗОВАТЕЛЯ:
{mod_str}

ФОРМАТ:
1. Исходное положение (2-3 пункта)
2. Выполнение (2-3 пункта)
3. Дыхание (1-2 пункта)
4. Частые ошибки (1-2 пункта)
5. Модификация под особенности пользователя (если нужно)

Кратко, чётко, безопасно. Можно использовать эмодзи для наглядности."""

    @classmethod
    def progress_analysis_prompt(cls, ctx: UserContext, progress_data: dict) -> str:
        """Prompt for analyzing progress"""
        return f"""Проанализируй прогресс пользователя и дай обратную связь.

ПОЛЬЗОВАТЕЛЬ:
- Имя: {ctx.name}
- Фаза: {ctx.current_phase}, неделя {ctx.current_week}
- Тренировок выполнено: {ctx.workouts_completed}

ДАННЫЕ ПРОГРЕССА:
{progress_data}

ЗАДАЧА:
1. Отметь успехи (конкретно)
2. Укажи области для улучшения (конструктивно)
3. Дай рекомендацию на следующую неделю
4. Мотивируй продолжать

Формат: 4-6 коротких абзацев. Честно, но поддерживающе."""

    @classmethod
    def safety_alert_prompt(cls, ctx: UserContext, symptoms: dict) -> str:
        """Prompt for safety alert analysis"""
        return f"""СРОЧНО: Оцени симптомы пользователя и определи уровень опасности.

СИМПТОМЫ:
{symptoms}

МЕДИЦИНСКИЙ ПРОФИЛЬ:
- ДЦП: {ctx.has_cp}
- Проблемы с сосудами: {ctx.has_vascular} ({ctx.vascular_details})
- Геморрой: {ctx.has_hemorrhoids}

ОПРЕДЕЛИ:
1. Уровень опасности: КРИТИЧЕСКИЙ / ВЫСОКИЙ / СРЕДНИЙ / НИЗКИЙ
2. Рекомендация: ПРЕКРАТИТЬ ТРЕНИРОВКУ / МОДИФИЦИРОВАТЬ / ПРОДОЛЖАТЬ С ОСТОРОЖНОСТЬЮ
3. Нужна ли медицинская помощь: ДА (срочно) / ДА (плановая) / НЕТ
4. Краткое объяснение для пользователя (2-3 предложения)

Будь консервативен — безопасность важнее всего."""
