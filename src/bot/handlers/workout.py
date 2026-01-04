"""
Workout flow handlers
"""
import json
from datetime import datetime
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.filters import Command

from src.config import Emoji
from src.database.session import db_manager
from src.database.repositories import UserRepository, WorkoutRepository, CheckInRepository
from src.ai.coach import ai_coach
from src.bot.states import WorkoutStates
from src.bot.keyboards import WorkoutKeyboards, MainMenuKeyboard, CommonKeyboards

router = Router(name="workout")


@router.message(Command("workout"))
async def cmd_workout(message: Message, state: FSMContext):
    """Show today's workout"""
    await show_workout(message, state)


@router.callback_query(F.data == "menu:workout")
async def callback_workout(callback: CallbackQuery, state: FSMContext):
    """Show workout from menu"""
    await callback.answer()
    await show_workout(callback.message, state, edit=True)


async def show_workout(message: Message, state: FSMContext, edit: bool = False):
    """Display today's workout"""
    async with db_manager.session() as session:
        user_repo = UserRepository(session)
        workout_repo = WorkoutRepository(session)
        checkin_repo = CheckInRepository(session)

        user = await user_repo.get_by_telegram_id(message.chat.id)

        if not user or not user.onboarding_complete:
            text = f"{Emoji.WARNING} Сначала заверши настройку профиля!"
            if edit:
                await message.edit_text(text, reply_markup=MainMenuKeyboard.get())
            else:
                await message.answer(text, reply_markup=MainMenuKeyboard.get())
            return

        # Check for today's check-in
        checkin = await checkin_repo.get_today(user.id)

        # Get or generate workout
        workout = await workout_repo.get_today(user.id)

        if not workout:
            # Generate new workout
            await state.update_data(generating=True)

            generating_text = f"{Emoji.BRAIN} Генерирую персональную тренировку..."
            if edit:
                await message.edit_text(generating_text)
            else:
                await message.answer(generating_text)

            # Determine workout type based on schedule
            workout_types = ["push", "pull", "legs", "full_body"]
            day_index = user.training_days_completed % len(workout_types)
            workout_type = workout_types[day_index]

            # Generate via AI
            try:
                workout_data = await ai_coach.generate_workout(
                    user=user,
                    workout_type=workout_type,
                    checkin=checkin,
                    equipment=["full_gym"]  # TODO: get from profile
                )
            except Exception as e:
                workout_data = get_fallback_workout(workout_type, user)

            # Create workout in DB
            workout = await workout_repo.create_workout(
                user_id=user.id,
                workout_type=workout_type,
                phase=user.current_phase,
                week=user.current_week
            )

            # Store workout data in state for now
            await state.update_data(
                workout_id=workout.id,
                workout_data=workout_data,
                current_exercise=0
            )

        # Display workout
        workout_data = (await state.get_data()).get('workout_data', {})

        # Build workout display
        readiness_text = ""
        if checkin:
            readiness_text = f"\n{Emoji.CHART} Готовность: {checkin.readiness_score:.0f}%"

        text = f"""
{Emoji.MUSCLE} <b>Тренировка #{user.training_days_completed + 1}</b>
{Emoji.CALENDAR} Фаза: {user.current_phase}, Неделя {user.current_week}
{readiness_text}

"""

        # Warmup
        if 'warmup' in workout_data:
            text += f"{Emoji.FIRE} <b>Разминка:</b>\n"
            for item in workout_data.get('warmup', []):
                text += f"• {item.get('name', 'Упражнение')} - {item.get('duration', '5 мин')}\n"
            text += "\n"

        # Main exercises
        if 'main' in workout_data:
            text += f"{Emoji.WEIGHT} <b>Основная часть:</b>\n"
            for i, ex in enumerate(workout_data.get('main', []), 1):
                name = ex.get('name', 'Упражнение')
                sets = ex.get('sets', 3)
                reps = ex.get('reps', '10')
                rpe = ex.get('rpe', 7)
                text += f"{i}. {name}\n"
                text += f"   {sets}×{reps} | RPE {rpe}\n"
            text += "\n"

        # Coach notes
        if 'coach_notes' in workout_data:
            text += f"{Emoji.BRAIN} <i>{workout_data.get('coach_notes')}</i>\n"

        if edit:
            await message.edit_text(text, reply_markup=WorkoutKeyboards.workout_actions())
        else:
            await message.answer(text, reply_markup=WorkoutKeyboards.workout_actions())

        await state.set_state(WorkoutStates.viewing_workout)


def get_fallback_workout(workout_type: str, user) -> dict:
    """Fallback workout if AI fails"""
    workouts = {
        "push": {
            "warmup": [{"name": "Разминка плеч", "duration": "5 мин"}],
            "main": [
                {"name": "Жим гантелей лёжа", "sets": 3, "reps": "10-12", "rpe": 6, "rest": "90 сек"},
                {"name": "Жим гантелей на наклонной", "sets": 3, "reps": "10-12", "rpe": 6, "rest": "90 сек"},
                {"name": "Разводки с гантелями", "sets": 3, "reps": "12-15", "rpe": 6, "rest": "60 сек"},
                {"name": "Жим на плечи сидя", "sets": 3, "reps": "10-12", "rpe": 6, "rest": "90 сек"},
            ],
            "cooldown": [{"name": "Растяжка", "duration": "5 мин"}],
            "coach_notes": "Контролируй дыхание: выдох на жим, вдох на опускание."
        },
        "pull": {
            "warmup": [{"name": "Разминка спины", "duration": "5 мин"}],
            "main": [
                {"name": "Тяга верхнего блока", "sets": 3, "reps": "10-12", "rpe": 6, "rest": "90 сек"},
                {"name": "Тяга гантели в наклоне", "sets": 3, "reps": "10-12", "rpe": 6, "rest": "90 сек"},
                {"name": "Тяга горизонтального блока", "sets": 3, "reps": "12-15", "rpe": 6, "rest": "60 сек"},
                {"name": "Сгибания на бицепс", "sets": 3, "reps": "12-15", "rpe": 6, "rest": "60 сек"},
            ],
            "cooldown": [{"name": "Растяжка", "duration": "5 мин"}],
            "coach_notes": "Сводь лопатки в каждом повторении."
        },
        "legs": {
            "warmup": [{"name": "Разминка ног", "duration": "5 мин"}],
            "main": [
                {"name": "Жим ногами (умеренный вес)", "sets": 3, "reps": "12-15", "rpe": 6, "rest": "90 сек"},
                {"name": "Разгибания ног", "sets": 3, "reps": "12-15", "rpe": 6, "rest": "60 сек"},
                {"name": "Сгибания ног", "sets": 3, "reps": "12-15", "rpe": 6, "rest": "60 сек"},
                {"name": "Подъёмы на носки", "sets": 3, "reps": "15-20", "rpe": 5, "rest": "60 сек"},
            ],
            "cooldown": [{"name": "Растяжка ног", "duration": "5 мин"}],
            "coach_notes": "Без натуживания! Контролируй дыхание."
        },
        "full_body": {
            "warmup": [{"name": "Общая разминка", "duration": "5 мин"}],
            "main": [
                {"name": "Жим гантелей лёжа", "sets": 3, "reps": "10-12", "rpe": 6, "rest": "90 сек"},
                {"name": "Тяга верхнего блока", "sets": 3, "reps": "10-12", "rpe": 6, "rest": "90 сек"},
                {"name": "Жим ногами", "sets": 3, "reps": "12-15", "rpe": 6, "rest": "90 сек"},
                {"name": "Жим на плечи", "sets": 3, "reps": "10-12", "rpe": 6, "rest": "60 сек"},
            ],
            "cooldown": [{"name": "Растяжка", "duration": "5 мин"}],
            "coach_notes": "Полное тело - хорошая база для восстановления формы!"
        }
    }
    return workouts.get(workout_type, workouts["full_body"])


@router.callback_query(WorkoutStates.viewing_workout, F.data == "workout:start")
async def start_workout(callback: CallbackQuery, state: FSMContext):
    """Start the workout"""
    data = await state.get_data()
    workout_data = data.get('workout_data', {})

    await state.update_data(
        workout_started_at=datetime.now().isoformat(),
        current_exercise=0,
        completed_exercises=[]
    )

    # Show first exercise
    exercises = workout_data.get('main', [])
    if exercises:
        await show_exercise(callback.message, state, exercises[0], 1, len(exercises))
        await state.set_state(WorkoutStates.doing_exercise)
    else:
        await callback.message.edit_text(
            f"{Emoji.WARNING} Упражнения не найдены!",
            reply_markup=MainMenuKeyboard.get()
        )

    await callback.answer("Тренировка началась! 💪")


async def show_exercise(message: Message, state: FSMContext, exercise: dict, num: int, total: int):
    """Display current exercise"""
    name = exercise.get('name', 'Упражнение')
    sets = exercise.get('sets', 3)
    reps = exercise.get('reps', '10')
    rpe = exercise.get('rpe', 7)
    rest = exercise.get('rest', '90 сек')
    notes = exercise.get('notes', '')

    text = f"""
{Emoji.WEIGHT} <b>Упражнение {num}/{total}</b>

<b>{name}</b>

{Emoji.TARGET} {sets} подхода × {reps} повторений
{Emoji.FIRE} Целевой RPE: {rpe}
{Emoji.CLOCK} Отдых: {rest}
"""

    if notes:
        text += f"\n{Emoji.BRAIN} <i>{notes}</i>"

    text += f"\n\n<i>Выполни все подходы и нажми \"Готово\"</i>"

    await message.edit_text(text, reply_markup=WorkoutKeyboards.exercise_actions())


@router.callback_query(WorkoutStates.doing_exercise, F.data == "exercise:done")
async def exercise_done(callback: CallbackQuery, state: FSMContext):
    """Mark exercise as done, ask for RPE"""
    await callback.message.edit_text(
        f"{Emoji.CHECK} <b>Упражнение выполнено!</b>\n\n"
        f"Как тяжело было? (RPE)\n\n"
        f"<i>RPE = сколько повторений мог ещё сделать:\n"
        f"5 = мог ещё много, 9 = почти на пределе</i>",
        reply_markup=WorkoutKeyboards.rpe_scale()
    )
    await state.set_state(WorkoutStates.logging_rpe)
    await callback.answer()


@router.callback_query(WorkoutStates.logging_rpe, F.data.startswith("rpe:"))
async def log_rpe(callback: CallbackQuery, state: FSMContext):
    """Log RPE and move to next exercise"""
    rpe = float(callback.data.split(":")[1])
    data = await state.get_data()

    current_idx = data.get('current_exercise', 0)
    completed = data.get('completed_exercises', [])
    completed.append({'index': current_idx, 'rpe': rpe})

    workout_data = data.get('workout_data', {})
    exercises = workout_data.get('main', [])

    next_idx = current_idx + 1
    await state.update_data(
        current_exercise=next_idx,
        completed_exercises=completed
    )

    if next_idx < len(exercises):
        # Show next exercise
        await show_exercise(
            callback.message, state,
            exercises[next_idx], next_idx + 1, len(exercises)
        )
        await state.set_state(WorkoutStates.doing_exercise)
    else:
        # Workout complete!
        await complete_workout(callback, state)

    await callback.answer()


@router.callback_query(WorkoutStates.doing_exercise, F.data == "exercise:skip")
async def skip_exercise(callback: CallbackQuery, state: FSMContext):
    """Skip current exercise"""
    data = await state.get_data()
    current_idx = data.get('current_exercise', 0)
    workout_data = data.get('workout_data', {})
    exercises = workout_data.get('main', [])

    next_idx = current_idx + 1
    await state.update_data(current_exercise=next_idx)

    if next_idx < len(exercises):
        await show_exercise(
            callback.message, state,
            exercises[next_idx], next_idx + 1, len(exercises)
        )
    else:
        await complete_workout(callback, state)

    await callback.answer("Упражнение пропущено")


@router.callback_query(WorkoutStates.doing_exercise, F.data == "exercise:explain")
async def explain_exercise(callback: CallbackQuery, state: FSMContext):
    """Explain exercise technique"""
    data = await state.get_data()
    current_idx = data.get('current_exercise', 0)
    workout_data = data.get('workout_data', {})
    exercises = workout_data.get('main', [])

    if current_idx < len(exercises):
        exercise_name = exercises[current_idx].get('name', 'Упражнение')

        async with db_manager.session() as session:
            user_repo = UserRepository(session)
            user = await user_repo.get_by_telegram_id(callback.from_user.id)

            if user:
                try:
                    explanation = await ai_coach.explain_exercise(user, exercise_name)
                except Exception:
                    explanation = "Извини, не могу загрузить объяснение сейчас."

                await callback.message.answer(
                    f"{Emoji.BOOK} <b>Техника: {exercise_name}</b>\n\n{explanation}",
                    reply_markup=CommonKeyboards.back_to_menu()
                )

    await callback.answer()


@router.callback_query(WorkoutStates.doing_exercise, F.data == "exercise:problem")
async def exercise_problem(callback: CallbackQuery, state: FSMContext):
    """Handle problem/pain during exercise"""
    await callback.message.edit_text(
        f"{Emoji.WARNING} <b>Проблема во время упражнения</b>\n\n"
        f"Что случилось?\n\n"
        f"• Если боль — <b>прекрати упражнение</b>\n"
        f"• Если дискомфорт — можно пропустить\n"
        f"• Если технические сложности — попроси объяснение\n\n"
        f"<i>Твоя безопасность — приоритет!</i>",
        reply_markup=WorkoutKeyboards.continue_or_finish()
    )
    await callback.answer()


async def complete_workout(callback: CallbackQuery, state: FSMContext):
    """Complete the workout"""
    data = await state.get_data()
    completed = data.get('completed_exercises', [])

    # Calculate stats
    total_exercises = len(completed)
    avg_rpe = sum(e.get('rpe', 7) for e in completed) / max(len(completed), 1)

    # Update database
    async with db_manager.session() as session:
        user_repo = UserRepository(session)
        user = await user_repo.get_by_telegram_id(callback.from_user.id)

        if user:
            user.training_days_completed += 1
            user.current_streak += 1
            if user.current_streak > user.longest_streak:
                user.longest_streak = user.current_streak

    await callback.message.edit_text(
        f"""
{Emoji.TROPHY} <b>ТРЕНИРОВКА ЗАВЕРШЕНА!</b>

{Emoji.SPARKLES} Отличная работа!

{Emoji.CHART} <b>Статистика:</b>
• Упражнений выполнено: {total_exercises}
• Средний RPE: {avg_rpe:.1f}

{Emoji.FIRE} Стрик: {data.get('streak', 1)} дней подряд!

<i>Не забудь про восстановление: вода, еда, сон!</i>
""",
        reply_markup=WorkoutKeyboards.workout_feedback()
    )
    await state.set_state(WorkoutStates.logging_feedback)


@router.callback_query(WorkoutStates.logging_feedback, F.data.startswith("feedback:"))
async def log_feedback(callback: CallbackQuery, state: FSMContext):
    """Log workout feedback"""
    feedback = callback.data.split(":")[1]

    feedback_texts = {
        "too_easy": "Слишком легко",
        "just_right": "В самый раз",
        "challenging": "Тяжеловато",
        "too_hard": "Слишком тяжело"
    }

    # AI would adjust next workout based on this
    response_text = {
        "too_easy": "Хорошо, в следующий раз добавлю нагрузку!",
        "just_right": "Отлично, продолжаем в том же духе!",
        "challenging": "Понял, буду следить за восстановлением.",
        "too_hard": "Принял! Следующая тренировка будет полегче."
    }

    await callback.message.edit_text(
        f"{Emoji.CHECK} <b>Обратная связь сохранена!</b>\n\n"
        f"Ты оценил тренировку: <i>{feedback_texts.get(feedback, feedback)}</i>\n\n"
        f"{Emoji.BRAIN} {response_text.get(feedback, '')}\n\n"
        f"До следующей тренировки! {Emoji.MUSCLE}",
        reply_markup=MainMenuKeyboard.get()
    )

    await state.clear()
    await callback.answer("Спасибо за обратную связь!")


@router.callback_query(F.data == "workout:finish")
async def finish_workout_early(callback: CallbackQuery, state: FSMContext):
    """Finish workout early"""
    await complete_workout(callback, state)
    await callback.answer()
