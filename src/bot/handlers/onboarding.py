"""
Onboarding flow handlers
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from datetime import date

from src.config import Emoji, Messages
from src.database.session import db_manager
from src.database.repositories import UserRepository, MedicalRepository
from src.bot.states import OnboardingStates
from src.bot.keyboards import OnboardingKeyboards, MainMenuKeyboard, CommonKeyboards

router = Router(name="onboarding")


# ============ START ONBOARDING ============

@router.callback_query(F.data == "onboarding:start")
async def start_onboarding(callback: CallbackQuery, state: FSMContext):
    """Start onboarding process"""
    await callback.message.edit_text(
        f"{Emoji.PENCIL} <b>Шаг 1 из 10: Имя</b>\n\n"
        f"Как тебя зовут?\n"
        f"<i>(Напиши своё имя)</i>",
        reply_markup=CommonKeyboards.cancel()
    )
    await state.set_state(OnboardingStates.waiting_name)
    await callback.answer()


# ============ BASIC INFO ============

@router.message(OnboardingStates.waiting_name)
async def process_name(message: Message, state: FSMContext):
    """Process name input"""
    name = message.text.strip()
    if len(name) < 2 or len(name) > 50:
        await message.answer(
            f"{Emoji.WARNING} Введи корректное имя (2-50 символов)"
        )
        return

    await state.update_data(name=name)

    await message.answer(
        f"Приятно познакомиться, <b>{name}</b>! {Emoji.WAVE}\n\n"
        f"{Emoji.PENCIL} <b>Шаг 2 из 10: Год рождения</b>\n\n"
        f"В каком году ты родился?\n"
        f"<i>(Напиши год, например: 1990)</i>",
        reply_markup=CommonKeyboards.cancel()
    )
    await state.set_state(OnboardingStates.waiting_birth_year)


@router.message(OnboardingStates.waiting_birth_year)
async def process_birth_year(message: Message, state: FSMContext):
    """Process birth year"""
    try:
        year = int(message.text.strip())
        current_year = date.today().year
        if year < 1940 or year > current_year - 10:
            raise ValueError("Invalid year")
        age = current_year - year
    except ValueError:
        await message.answer(
            f"{Emoji.WARNING} Введи корректный год рождения (например: 1990)"
        )
        return

    await state.update_data(birth_year=year, age=age)

    await message.answer(
        f"{Emoji.PENCIL} <b>Шаг 3 из 10: Пол</b>\n\n"
        f"Укажи свой пол:",
        reply_markup=OnboardingKeyboards.gender()
    )
    await state.set_state(OnboardingStates.waiting_gender)


@router.callback_query(OnboardingStates.waiting_gender, F.data.startswith("gender:"))
async def process_gender(callback: CallbackQuery, state: FSMContext):
    """Process gender selection"""
    gender = callback.data.split(":")[1]
    await state.update_data(gender=gender)

    await callback.message.edit_text(
        f"{Emoji.PENCIL} <b>Шаг 4 из 10: Рост</b>\n\n"
        f"Какой у тебя рост в сантиметрах?\n"
        f"<i>(Например: 175)</i>",
        reply_markup=CommonKeyboards.cancel()
    )
    await state.set_state(OnboardingStates.waiting_height)
    await callback.answer()


@router.message(OnboardingStates.waiting_height)
async def process_height(message: Message, state: FSMContext):
    """Process height"""
    try:
        height = float(message.text.strip().replace(",", "."))
        if height < 100 or height > 250:
            raise ValueError()
    except ValueError:
        await message.answer(
            f"{Emoji.WARNING} Введи рост в сантиметрах (100-250)"
        )
        return

    await state.update_data(height=height)

    await message.answer(
        f"{Emoji.PENCIL} <b>Шаг 5 из 10: Вес</b>\n\n"
        f"Какой у тебя текущий вес в килограммах?\n"
        f"<i>(Например: 80)</i>",
        reply_markup=CommonKeyboards.cancel()
    )
    await state.set_state(OnboardingStates.waiting_weight)


@router.message(OnboardingStates.waiting_weight)
async def process_weight(message: Message, state: FSMContext):
    """Process weight - then ask about CP"""
    try:
        weight = float(message.text.strip().replace(",", "."))
        if weight < 30 or weight > 300:
            raise ValueError()
    except ValueError:
        await message.answer(
            f"{Emoji.WARNING} Введи вес в килограммах (30-300)"
        )
        return

    await state.update_data(weight=weight)

    # Now medical conditions
    await message.answer(
        f"{Emoji.HEARTBEAT} <b>Шаг 6 из 10: Здоровье</b>\n\n"
        f"Теперь несколько важных вопросов о здоровье.\n"
        f"Это нужно для твоей безопасности и правильного подбора программы.\n\n"
        f"<b>У тебя есть ДЦП (детский церебральный паралич)?</b>",
        reply_markup=OnboardingKeyboards.yes_no("cp")
    )
    await state.set_state(OnboardingStates.asking_cp)


# ============ MEDICAL CONDITIONS ============

@router.callback_query(OnboardingStates.asking_cp, F.data.startswith("cp:"))
async def process_cp(callback: CallbackQuery, state: FSMContext):
    """Process CP question"""
    has_cp = callback.data.split(":")[1] == "yes"
    await state.update_data(has_cp=has_cp)

    if has_cp:
        await callback.message.edit_text(
            f"{Emoji.HEARTBEAT} <b>ДЦП: Детали</b>\n\n"
            f"Какие области затронуты?\n"
            f"<i>(Напиши кратко, например: \"ноги, координация\")</i>",
            reply_markup=CommonKeyboards.cancel()
        )
        await state.set_state(OnboardingStates.asking_cp_details)
    else:
        await ask_vascular(callback, state)

    await callback.answer()


@router.message(OnboardingStates.asking_cp_details)
async def process_cp_details(message: Message, state: FSMContext):
    """Process CP details"""
    await state.update_data(cp_details=message.text.strip())

    # Continue to vascular
    await message.answer(
        f"{Emoji.HEARTBEAT} <b>Сосуды</b>\n\n"
        f"Есть ли проблемы с сосудами?\n"
        f"<i>(Особенно шейные сосуды, головы)</i>",
        reply_markup=OnboardingKeyboards.yes_no("vascular")
    )
    await state.set_state(OnboardingStates.asking_vascular)


async def ask_vascular(callback: CallbackQuery, state: FSMContext):
    """Ask about vascular issues"""
    await callback.message.edit_text(
        f"{Emoji.HEARTBEAT} <b>Сосуды</b>\n\n"
        f"Есть ли проблемы с сосудами?\n"
        f"<i>(Особенно шейные сосуды, головы)</i>",
        reply_markup=OnboardingKeyboards.yes_no("vascular")
    )
    await state.set_state(OnboardingStates.asking_vascular)


@router.callback_query(OnboardingStates.asking_vascular, F.data.startswith("vascular:"))
async def process_vascular(callback: CallbackQuery, state: FSMContext):
    """Process vascular question"""
    has_vascular = callback.data.split(":")[1] == "yes"
    await state.update_data(has_vascular=has_vascular)

    if has_vascular:
        await callback.message.edit_text(
            f"{Emoji.HEARTBEAT} <b>Сосуды: Детали</b>\n\n"
            f"Опиши кратко проблему:\n"
            f"<i>(Например: \"проблемы с сосудами шеи\")</i>",
            reply_markup=CommonKeyboards.cancel()
        )
        await state.set_state(OnboardingStates.asking_vascular_details)
    else:
        await ask_hemorrhoids(callback, state)

    await callback.answer()


@router.message(OnboardingStates.asking_vascular_details)
async def process_vascular_details(message: Message, state: FSMContext):
    """Process vascular details"""
    await state.update_data(vascular_details=message.text.strip())

    await message.answer(
        f"{Emoji.HEARTBEAT} <b>Геморрой</b>\n\n"
        f"Есть ли у тебя геморрой?",
        reply_markup=OnboardingKeyboards.yes_no("hemorrhoids")
    )
    await state.set_state(OnboardingStates.asking_hemorrhoids)


async def ask_hemorrhoids(callback: CallbackQuery, state: FSMContext):
    """Ask about hemorrhoids"""
    await callback.message.edit_text(
        f"{Emoji.HEARTBEAT} <b>Геморрой</b>\n\n"
        f"Есть ли у тебя геморрой?",
        reply_markup=OnboardingKeyboards.yes_no("hemorrhoids")
    )
    await state.set_state(OnboardingStates.asking_hemorrhoids)


@router.callback_query(OnboardingStates.asking_hemorrhoids, F.data.startswith("hemorrhoids:"))
async def process_hemorrhoids(callback: CallbackQuery, state: FSMContext):
    """Process hemorrhoids question"""
    has_hemorrhoids = callback.data.split(":")[1] == "yes"
    await state.update_data(has_hemorrhoids=has_hemorrhoids)

    if has_hemorrhoids:
        await callback.message.edit_text(
            f"{Emoji.HEARTBEAT} <b>Геморрой: Степень</b>\n\n"
            f"Какой степени тяжести?",
            reply_markup=OnboardingKeyboards.severity()
        )
        await state.set_state(OnboardingStates.asking_hemorrhoid_severity)
    else:
        await ask_experience(callback, state)

    await callback.answer()


@router.callback_query(OnboardingStates.asking_hemorrhoid_severity, F.data.startswith("severity:"))
async def process_hemorrhoid_severity(callback: CallbackQuery, state: FSMContext):
    """Process hemorrhoid severity"""
    severity = callback.data.split(":")[1]
    await state.update_data(hemorrhoid_severity=severity)
    await ask_experience(callback, state)
    await callback.answer()


# ============ TRAINING EXPERIENCE ============

async def ask_experience(callback: CallbackQuery, state: FSMContext):
    """Ask about training experience"""
    await callback.message.edit_text(
        f"{Emoji.MUSCLE} <b>Шаг 7 из 10: Опыт</b>\n\n"
        f"Какой у тебя уровень тренировочного опыта?",
        reply_markup=OnboardingKeyboards.experience_level()
    )
    await state.set_state(OnboardingStates.asking_experience)


@router.callback_query(OnboardingStates.asking_experience, F.data.startswith("exp:"))
async def process_experience(callback: CallbackQuery, state: FSMContext):
    """Process experience level"""
    level = callback.data.split(":")[1]
    await state.update_data(fitness_level=level)

    if level == "returning":
        await callback.message.edit_text(
            f"{Emoji.MUSCLE} <b>Перерыв</b>\n\n"
            f"Сколько лет был перерыв в тренировках?\n"
            f"<i>(Напиши число)</i>",
            reply_markup=CommonKeyboards.cancel()
        )
        await state.set_state(OnboardingStates.asking_break_duration)
    else:
        await state.update_data(years_break=0)
        await ask_goal(callback, state)

    await callback.answer()


@router.message(OnboardingStates.asking_break_duration)
async def process_break_duration(message: Message, state: FSMContext):
    """Process break duration"""
    try:
        years = int(message.text.strip())
        if years < 0 or years > 50:
            raise ValueError()
    except ValueError:
        await message.answer(f"{Emoji.WARNING} Введи число лет (0-50)")
        return

    await state.update_data(years_break=years)

    await message.answer(
        f"{Emoji.TARGET} <b>Шаг 8 из 10: Цель</b>\n\n"
        f"Какая твоя главная цель?",
        reply_markup=OnboardingKeyboards.training_goal()
    )
    await state.set_state(OnboardingStates.asking_primary_goal)


async def ask_goal(callback: CallbackQuery, state: FSMContext):
    """Ask about training goal"""
    await callback.message.edit_text(
        f"{Emoji.TARGET} <b>Шаг 8 из 10: Цель</b>\n\n"
        f"Какая твоя главная цель?",
        reply_markup=OnboardingKeyboards.training_goal()
    )
    await state.set_state(OnboardingStates.asking_primary_goal)


@router.callback_query(OnboardingStates.asking_primary_goal, F.data.startswith("goal:"))
async def process_goal(callback: CallbackQuery, state: FSMContext):
    """Process training goal"""
    goal = callback.data.split(":")[1]
    await state.update_data(primary_goal=goal)

    await callback.message.edit_text(
        f"{Emoji.TARGET} <b>Фокус упражнений</b>\n\n"
        f"На каких упражнениях хочешь сфокусироваться?",
        reply_markup=OnboardingKeyboards.focus_exercises()
    )
    await state.set_state(OnboardingStates.asking_focus)
    await callback.answer()


@router.callback_query(OnboardingStates.asking_focus, F.data.startswith("focus:"))
async def process_focus(callback: CallbackQuery, state: FSMContext):
    """Process focus exercises"""
    focus = callback.data.split(":")[1]
    await state.update_data(focus_exercises=focus)

    await callback.message.edit_text(
        f"{Emoji.CALENDAR} <b>Шаг 9 из 10: Расписание</b>\n\n"
        f"Сколько дней в неделю готов тренироваться?",
        reply_markup=OnboardingKeyboards.days_per_week()
    )
    await state.set_state(OnboardingStates.asking_days_per_week)
    await callback.answer()


@router.callback_query(OnboardingStates.asking_days_per_week, F.data.startswith("days:"))
async def process_days(callback: CallbackQuery, state: FSMContext):
    """Process days per week"""
    days = int(callback.data.split(":")[1])
    await state.update_data(days_per_week=days)

    await callback.message.edit_text(
        f"{Emoji.CLOCK} <b>Длительность тренировки</b>\n\n"
        f"Сколько времени готов тратить на одну тренировку?",
        reply_markup=OnboardingKeyboards.session_duration()
    )
    await state.set_state(OnboardingStates.asking_session_duration)
    await callback.answer()


@router.callback_query(OnboardingStates.asking_session_duration, F.data.startswith("duration:"))
async def process_duration(callback: CallbackQuery, state: FSMContext):
    """Process session duration"""
    duration = int(callback.data.split(":")[1])
    await state.update_data(session_duration=duration)

    await callback.message.edit_text(
        f"{Emoji.WEIGHT} <b>Шаг 10 из 10: Оборудование</b>\n\n"
        f"Какое оборудование доступно?",
        reply_markup=OnboardingKeyboards.equipment()
    )
    await state.set_state(OnboardingStates.asking_equipment)
    await callback.answer()


@router.callback_query(OnboardingStates.asking_equipment, F.data.startswith("equip:"))
async def process_equipment(callback: CallbackQuery, state: FSMContext):
    """Process equipment and show summary"""
    equipment = callback.data.split(":")[1]
    await state.update_data(equipment=equipment)

    # Get all data
    data = await state.get_data()

    # Build summary
    summary = f"""
{Emoji.CHECK} <b>Проверь свой профиль:</b>

{Emoji.PENCIL} <b>Основное:</b>
• Имя: {data.get('name', 'Не указано')}
• Возраст: {data.get('age', '?')} лет
• Рост: {data.get('height', '?')} см
• Вес: {data.get('weight', '?')} кг

{Emoji.HEARTBEAT} <b>Здоровье:</b>
• ДЦП: {'Да' if data.get('has_cp') else 'Нет'}
• Сосуды: {'Да' if data.get('has_vascular') else 'Нет'}
• Геморрой: {'Да' if data.get('has_hemorrhoids') else 'Нет'}

{Emoji.TARGET} <b>Тренировки:</b>
• Цель: {data.get('primary_goal', '?')}
• Дней в неделю: {data.get('days_per_week', '?')}
• Длительность: {data.get('session_duration', '?')} мин

Всё верно?
"""

    await callback.message.edit_text(
        summary,
        reply_markup=OnboardingKeyboards.confirm()
    )
    await state.set_state(OnboardingStates.confirming)
    await callback.answer()


# ============ CONFIRMATION ============

@router.callback_query(OnboardingStates.confirming, F.data == "onboarding:confirm")
async def confirm_onboarding(callback: CallbackQuery, state: FSMContext):
    """Confirm and save onboarding data"""
    data = await state.get_data()

    async with db_manager.session() as session:
        user_repo = UserRepository(session)
        user = await user_repo.get_by_telegram_id(callback.from_user.id)

        if user:
            # Update user
            user.first_name = data.get('name', user.first_name)

            # Update medical profile
            if user.medical_profile:
                user.medical_profile.birth_date = date(data.get('birth_year', 1990), 1, 1)
                user.medical_profile.gender = data.get('gender')
                user.medical_profile.height_cm = data.get('height')
                user.medical_profile.weight_kg = data.get('weight')

                user.medical_profile.has_cerebral_palsy = data.get('has_cp', False)
                user.medical_profile.cp_affected_areas = data.get('cp_details', '')
                user.medical_profile.has_vascular_issues = data.get('has_vascular', False)
                user.medical_profile.vascular_details = data.get('vascular_details', '')
                user.medical_profile.has_hemorrhoids = data.get('has_hemorrhoids', False)
                user.medical_profile.hemorrhoid_severity = data.get('hemorrhoid_severity', '')

                # Compute restrictions
                user.medical_profile.compute_contraindications()

            # Update training profile
            if user.training_profile:
                user.training_profile.fitness_level = data.get('fitness_level', 'returning')
                user.training_profile.years_break = data.get('years_break', 0)
                user.training_profile.primary_goal = data.get('primary_goal', 'strength')
                user.training_profile.focus_exercises = data.get('focus_exercises', '')
                user.training_profile.available_days_per_week = data.get('days_per_week', 3)
                user.training_profile.session_duration_minutes = data.get('session_duration', 60)

            # Complete onboarding
            await user_repo.complete_onboarding(user)

    await state.clear()

    # Show success message
    await callback.message.edit_text(
        f"{Emoji.SPARKLES} <b>Профиль создан!</b>\n\n"
        f"Отлично, {data.get('name')}! Теперь я знаю тебя лучше\n"
        f"и могу создать персонализированную программу.\n\n"
        f"{Emoji.FIRE} Твой путь к силе начинается!\n\n"
        f"<i>Я учту твои особенности здоровья и сделаю\n"
        f"тренировки безопасными и эффективными.</i>",
        reply_markup=MainMenuKeyboard.get()
    )
    await callback.answer("Профиль сохранён!")


@router.callback_query(OnboardingStates.confirming, F.data == "onboarding:edit")
async def edit_onboarding(callback: CallbackQuery, state: FSMContext):
    """Restart onboarding"""
    await callback.message.edit_text(
        f"{Emoji.PENCIL} <b>Шаг 1 из 10: Имя</b>\n\n"
        f"Как тебя зовут?\n"
        f"<i>(Напиши своё имя)</i>",
        reply_markup=CommonKeyboards.cancel()
    )
    await state.set_state(OnboardingStates.waiting_name)
    await callback.answer()
