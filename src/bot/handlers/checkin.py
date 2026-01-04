"""
Daily check-in handlers
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.filters import Command

from src.config import Emoji
from src.database.session import db_manager
from src.database.repositories import UserRepository, CheckInRepository
from src.ai.coach import ai_coach
from src.bot.states import CheckInStates
from src.bot.keyboards import CheckInKeyboards, MainMenuKeyboard, CommonKeyboards

router = Router(name="checkin")


@router.message(Command("checkin"))
async def cmd_checkin(message: Message, state: FSMContext):
    """Start daily check-in"""
    await start_checkin(message, state)


@router.callback_query(F.data == "menu:checkin")
async def callback_checkin(callback: CallbackQuery, state: FSMContext):
    """Start check-in from menu"""
    await callback.answer()
    await start_checkin(callback.message, state, edit=True)


async def start_checkin(message: Message, state: FSMContext, edit: bool = False):
    """Start the check-in flow"""
    text = f"""
{Emoji.SUN} <b>Утренний чек-ин</b>

Давай проверим, как ты себя чувствуешь сегодня.
Это поможет мне подобрать оптимальную нагрузку.

<b>Сколько часов ты спал?</b>
"""

    if edit:
        await message.edit_text(text, reply_markup=CheckInKeyboards.sleep_hours())
    else:
        await message.answer(text, reply_markup=CheckInKeyboards.sleep_hours())

    await state.set_state(CheckInStates.asking_sleep_hours)


@router.callback_query(CheckInStates.asking_sleep_hours, F.data.startswith("sleep_h:"))
async def process_sleep_hours(callback: CallbackQuery, state: FSMContext):
    """Process sleep hours"""
    hours = float(callback.data.split(":")[1])
    await state.update_data(sleep_hours=hours)

    await callback.message.edit_text(
        f"{Emoji.SLEEP} <b>Качество сна</b>\n\n"
        f"Как оцениваешь качество сна?\n"
        f"<i>(1 = ужасно, 10 = отлично)</i>",
        reply_markup=CheckInKeyboards.scale_1_10("sleep_q")
    )
    await state.set_state(CheckInStates.asking_sleep_quality)
    await callback.answer()


@router.callback_query(CheckInStates.asking_sleep_quality, F.data.startswith("sleep_q:"))
async def process_sleep_quality(callback: CallbackQuery, state: FSMContext):
    """Process sleep quality"""
    quality = int(callback.data.split(":")[1])
    await state.update_data(sleep_quality=quality)

    await callback.message.edit_text(
        f"{Emoji.ENERGY} <b>Уровень энергии</b>\n\n"
        f"Как твоя энергия сейчас?\n"
        f"<i>(1 = совсем нет сил, 10 = заряжен на максимум)</i>",
        reply_markup=CheckInKeyboards.scale_1_10("energy")
    )
    await state.set_state(CheckInStates.asking_energy)
    await callback.answer()


@router.callback_query(CheckInStates.asking_energy, F.data.startswith("energy:"))
async def process_energy(callback: CallbackQuery, state: FSMContext):
    """Process energy level"""
    energy = int(callback.data.split(":")[1])
    await state.update_data(energy_level=energy)

    await callback.message.edit_text(
        f"{Emoji.MUSCLE} <b>Ощущение в теле</b>\n\n"
        f"Как себя чувствует тело?",
        reply_markup=CheckInKeyboards.body_feeling()
    )
    await state.set_state(CheckInStates.asking_body_feeling)
    await callback.answer()


@router.callback_query(CheckInStates.asking_body_feeling, F.data.startswith("body:"))
async def process_body_feeling(callback: CallbackQuery, state: FSMContext):
    """Process body feeling"""
    feeling = callback.data.split(":")[1]
    await state.update_data(body_feeling=feeling)

    await callback.message.edit_text(
        f"{Emoji.BRAIN} <b>Уровень стресса</b>\n\n"
        f"Насколько ты сейчас в стрессе?\n"
        f"<i>(1 = спокоен как удав, 10 = очень напряжён)</i>",
        reply_markup=CheckInKeyboards.scale_1_10("stress")
    )
    await state.set_state(CheckInStates.asking_stress)
    await callback.answer()


@router.callback_query(CheckInStates.asking_stress, F.data.startswith("stress:"))
async def process_stress(callback: CallbackQuery, state: FSMContext):
    """Process stress level"""
    stress = int(callback.data.split(":")[1])
    await state.update_data(stress_level=stress)

    # Check if user has CP - ask about spasticity
    async with db_manager.session() as session:
        user_repo = UserRepository(session)
        user = await user_repo.get_by_telegram_id(callback.from_user.id)

        if user and user.medical_profile and user.medical_profile.has_cerebral_palsy:
            await callback.message.edit_text(
                f"{Emoji.HEARTBEAT} <b>Спастичность</b>\n\n"
                f"Как уровень спастичности сегодня?\n"
                f"<i>(1 = минимальная, 10 = очень высокая)</i>",
                reply_markup=CheckInKeyboards.scale_1_10("spasticity")
            )
            await state.set_state(CheckInStates.asking_spasticity)
        elif user and user.medical_profile and user.medical_profile.has_hemorrhoids:
            await callback.message.edit_text(
                f"{Emoji.HEARTBEAT} <b>Симптомы</b>\n\n"
                f"Как симптомы геморроя сегодня?\n"
                f"<i>(1 = нет симптомов, 10 = сильные симптомы)</i>",
                reply_markup=CheckInKeyboards.scale_1_10("hemorrhoids")
            )
            await state.set_state(CheckInStates.asking_hemorrhoid_symptoms)
        else:
            await finish_checkin(callback, state)

    await callback.answer()


@router.callback_query(CheckInStates.asking_spasticity, F.data.startswith("spasticity:"))
async def process_spasticity(callback: CallbackQuery, state: FSMContext):
    """Process spasticity level"""
    spasticity = int(callback.data.split(":")[1])
    await state.update_data(spasticity_level=spasticity)

    # Check for hemorrhoids too
    async with db_manager.session() as session:
        user_repo = UserRepository(session)
        user = await user_repo.get_by_telegram_id(callback.from_user.id)

        if user and user.medical_profile and user.medical_profile.has_hemorrhoids:
            await callback.message.edit_text(
                f"{Emoji.HEARTBEAT} <b>Симптомы</b>\n\n"
                f"Как симптомы геморроя сегодня?\n"
                f"<i>(1 = нет симптомов, 10 = сильные симптомы)</i>",
                reply_markup=CheckInKeyboards.scale_1_10("hemorrhoids")
            )
            await state.set_state(CheckInStates.asking_hemorrhoid_symptoms)
        else:
            await finish_checkin(callback, state)

    await callback.answer()


@router.callback_query(CheckInStates.asking_hemorrhoid_symptoms, F.data.startswith("hemorrhoids:"))
async def process_hemorrhoid_symptoms(callback: CallbackQuery, state: FSMContext):
    """Process hemorrhoid symptoms"""
    symptoms = int(callback.data.split(":")[1])
    await state.update_data(hemorrhoid_symptoms=symptoms)
    await finish_checkin(callback, state)
    await callback.answer()


async def finish_checkin(callback: CallbackQuery, state: FSMContext):
    """Finish check-in and save data"""
    data = await state.get_data()

    # Save to database
    async with db_manager.session() as session:
        user_repo = UserRepository(session)
        checkin_repo = CheckInRepository(session)

        user = await user_repo.get_by_telegram_id(callback.from_user.id)

        if user:
            checkin = await checkin_repo.create_or_update(
                user_id=user.id,
                sleep_duration_hours=data.get('sleep_hours'),
                sleep_quality=data.get('sleep_quality'),
                energy_level=data.get('energy_level'),
                body_feeling=data.get('body_feeling'),
                stress_level=data.get('stress_level'),
                spasticity_level=data.get('spasticity_level'),
                hemorrhoid_symptoms=data.get('hemorrhoid_symptoms'),
            )

            readiness = checkin.readiness_score
            recommendation = checkin.workout_recommendation

            # Get AI analysis
            try:
                ai_analysis = await ai_coach.analyze_morning_checkin(user, checkin)
            except Exception:
                ai_analysis = None

            # Build response
            if readiness >= 80:
                status_emoji = Emoji.FIRE
                status_text = "Отличная готовность!"
            elif readiness >= 60:
                status_emoji = Emoji.CHECK
                status_text = "Хорошая готовность"
            else:
                status_emoji = Emoji.SLEEP
                status_text = "Рекомендуется отдых"

            response = f"""
{Emoji.CHECK} <b>Чек-ин завершён!</b>

{status_emoji} <b>Готовность: {readiness:.0f}%</b>
{status_text}

{Emoji.CHART} <b>Твои показатели:</b>
• Сон: {data.get('sleep_hours', '?')}ч (качество: {data.get('sleep_quality', '?')}/10)
• Энергия: {data.get('energy_level', '?')}/10
• Стресс: {data.get('stress_level', '?')}/10
"""

            if data.get('spasticity_level'):
                response += f"• Спастичность: {data.get('spasticity_level')}/10\n"
            if data.get('hemorrhoid_symptoms'):
                response += f"• Симптомы: {data.get('hemorrhoid_symptoms')}/10\n"

            if ai_analysis:
                response += f"\n{Emoji.BRAIN} <b>Рекомендация тренера:</b>\n{ai_analysis}"

            await callback.message.edit_text(
                response,
                reply_markup=MainMenuKeyboard.get()
            )

    await state.clear()
