"""
Progress tracking handlers
"""
from datetime import date, timedelta
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.filters import Command

from src.config import Emoji
from src.database.session import db_manager
from src.database.repositories import (
    UserRepository, WorkoutRepository, CheckInRepository,
    ProgressRepository, AchievementRepository
)
from src.bot.keyboards import ProgressKeyboards, MainMenuKeyboard, CommonKeyboards

router = Router(name="progress")


@router.message(Command("progress"))
async def cmd_progress(message: Message):
    """Show progress overview"""
    await show_progress_overview(message)


@router.callback_query(F.data == "menu:progress")
async def callback_progress(callback: CallbackQuery):
    """Show progress from menu"""
    await callback.answer()
    await show_progress_overview(callback.message, edit=True)


async def show_progress_overview(message: Message, edit: bool = False):
    """Display progress overview"""
    async with db_manager.session() as session:
        user_repo = UserRepository(session)
        workout_repo = WorkoutRepository(session)
        checkin_repo = CheckInRepository(session)

        user = await user_repo.get_by_telegram_id(message.chat.id)

        if not user:
            text = f"{Emoji.WARNING} Профиль не найден. Используй /start"
        else:
            # Get stats
            recent_workouts = await workout_repo.get_recent(user.id, days=7)
            completed_this_week = len([w for w in recent_workouts if w.status == "completed"])

            checkin_avgs = await checkin_repo.get_averages(user.id, days=7)

            # Build progress text
            text = f"""
{Emoji.CHART} <b>Твой прогресс</b>

{Emoji.TROPHY} <b>Общая статистика:</b>
• Всего тренировок: {user.training_days_completed}
• Текущий стрик: {user.current_streak} дней
• Лучший стрик: {user.longest_streak} дней
• Фаза: {user.current_phase}
• Неделя: {user.current_week}

{Emoji.CALENDAR} <b>Эта неделя:</b>
• Тренировок: {completed_this_week}
"""

            if checkin_avgs:
                text += f"""
{Emoji.CHART} <b>Средние показатели (7 дней):</b>
• Сон: {checkin_avgs.get('avg_sleep', 0):.1f}/10
• Энергия: {checkin_avgs.get('avg_energy', 0):.1f}/10
• Стресс: {checkin_avgs.get('avg_stress', 0):.1f}/10
• Готовность: {checkin_avgs.get('avg_readiness', 0):.0f}%
"""

            # Motivation based on progress
            if user.current_streak >= 7:
                text += f"\n{Emoji.FIRE} <b>Неделя подряд! Отличный результат!</b>"
            elif user.current_streak >= 3:
                text += f"\n{Emoji.SPARKLES} <b>Хороший стрик! Продолжай!</b>"
            elif user.training_days_completed > 0:
                text += f"\n{Emoji.MUSCLE} <b>Каждая тренировка — шаг вперёд!</b>"
            else:
                text += f"\n{Emoji.ROCKET} <b>Время начать свой путь!</b>"

    if edit:
        await message.edit_text(text, reply_markup=ProgressKeyboards.progress_menu())
    else:
        await message.answer(text, reply_markup=ProgressKeyboards.progress_menu())


@router.callback_query(F.data == "progress:charts")
async def progress_charts(callback: CallbackQuery):
    """Show progress charts (text version for now)"""
    async with db_manager.session() as session:
        user_repo = UserRepository(session)
        checkin_repo = CheckInRepository(session)

        user = await user_repo.get_by_telegram_id(callback.from_user.id)

        if user:
            checkins = await checkin_repo.get_recent(user.id, days=7)

            text = f"{Emoji.CHART} <b>Графики за неделю</b>\n\n"

            if checkins:
                text += "<b>Энергия:</b>\n"
                for c in reversed(checkins):
                    bar = "█" * (c.energy_level or 0) + "░" * (10 - (c.energy_level or 0))
                    text += f"{c.check_date.strftime('%d.%m')}: {bar} {c.energy_level or 0}\n"

                text += "\n<b>Сон:</b>\n"
                for c in reversed(checkins):
                    bar = "█" * (c.sleep_quality or 0) + "░" * (10 - (c.sleep_quality or 0))
                    text += f"{c.check_date.strftime('%d.%m')}: {bar} {c.sleep_quality or 0}\n"
            else:
                text += "<i>Нет данных. Делай ежедневные чек-ины!</i>"

            await callback.message.edit_text(text, reply_markup=CommonKeyboards.back_to_menu())
        else:
            await callback.message.edit_text(
                f"{Emoji.WARNING} Профиль не найден",
                reply_markup=CommonKeyboards.back_to_menu()
            )

    await callback.answer()


@router.callback_query(F.data == "progress:prs")
async def progress_prs(callback: CallbackQuery):
    """Show personal records"""
    async with db_manager.session() as session:
        user_repo = UserRepository(session)
        progress_repo = ProgressRepository(session)

        user = await user_repo.get_by_telegram_id(callback.from_user.id)

        if user:
            prs = await progress_repo.get_personal_bests(user.id)

            if prs:
                text = f"{Emoji.TROPHY} <b>Личные рекорды</b>\n\n"
                for pr in prs[:10]:
                    text += (
                        f"{Emoji.MEDAL} <b>{pr.exercise_code}</b>\n"
                        f"   {pr.weight_kg}кг × {pr.reps} (≈{pr.estimated_1rm:.0f}кг 1ПМ)\n"
                        f"   <i>{pr.record_date.strftime('%d.%m.%Y')}</i>\n\n"
                    )
            else:
                text = f"""
{Emoji.TROPHY} <b>Личные рекорды</b>

Пока нет записанных рекордов.

<i>Рекорды записываются автоматически
когда ты логируешь упражнения в тренировках.</i>

{Emoji.MUSCLE} Начни тренироваться!
"""

            await callback.message.edit_text(text, reply_markup=CommonKeyboards.back_to_menu())
        else:
            await callback.message.edit_text(
                f"{Emoji.WARNING} Профиль не найден",
                reply_markup=CommonKeyboards.back_to_menu()
            )

    await callback.answer()


@router.callback_query(F.data == "progress:history")
async def progress_history(callback: CallbackQuery):
    """Show workout history"""
    async with db_manager.session() as session:
        user_repo = UserRepository(session)
        workout_repo = WorkoutRepository(session)

        user = await user_repo.get_by_telegram_id(callback.from_user.id)

        if user:
            workouts = await workout_repo.get_recent(user.id, days=14)

            if workouts:
                text = f"{Emoji.CALENDAR} <b>История тренировок</b>\n\n"
                for w in workouts:
                    status_emoji = Emoji.CHECK if w.status == "completed" else Emoji.CROSS
                    text += (
                        f"{status_emoji} <b>{w.workout_date.strftime('%d.%m')}</b> — "
                        f"{w.workout_type}\n"
                    )
                    if w.actual_rpe:
                        text += f"   RPE: {w.actual_rpe:.1f}"
                    if w.duration_minutes:
                        text += f" | {w.duration_minutes} мин"
                    text += "\n"
            else:
                text = f"""
{Emoji.CALENDAR} <b>История тренировок</b>

Пока нет записей о тренировках.

{Emoji.MUSCLE} Начни тренироваться, чтобы видеть свою историю!
"""

            await callback.message.edit_text(text, reply_markup=CommonKeyboards.back_to_menu())
        else:
            await callback.message.edit_text(
                f"{Emoji.WARNING} Профиль не найден",
                reply_markup=CommonKeyboards.back_to_menu()
            )

    await callback.answer()


@router.callback_query(F.data == "progress:measurements")
async def progress_measurements(callback: CallbackQuery):
    """Show body measurements"""
    async with db_manager.session() as session:
        user_repo = UserRepository(session)
        user = await user_repo.get_by_telegram_id(callback.from_user.id)

        if user and user.medical_profile:
            med = user.medical_profile
            text = f"""
{Emoji.MUSCLE} <b>Измерения тела</b>

<b>Текущие данные:</b>
• Рост: {med.height_cm or '?'} см
• Вес: {med.weight_kg or '?'} кг

<i>Скоро: отслеживание изменений веса,
обхватов и прогресс-фото!</i>

{Emoji.CHART} Записывай вес командой:
<code>/weight 80.5</code>
"""
        else:
            text = f"{Emoji.WARNING} Данные не найдены"

    await callback.message.edit_text(text, reply_markup=CommonKeyboards.back_to_menu())
    await callback.answer()


@router.message(Command("weight"))
async def cmd_weight(message: Message):
    """Log weight"""
    try:
        parts = message.text.split()
        if len(parts) < 2:
            await message.answer(
                f"{Emoji.WEIGHT} Укажи вес:\n"
                f"<code>/weight 80.5</code>"
            )
            return

        weight = float(parts[1].replace(",", "."))
        if weight < 30 or weight > 300:
            raise ValueError()

        async with db_manager.session() as session:
            user_repo = UserRepository(session)
            user = await user_repo.get_by_telegram_id(message.from_user.id)

            if user and user.medical_profile:
                old_weight = user.medical_profile.weight_kg
                user.medical_profile.weight_kg = weight

                if old_weight:
                    diff = weight - old_weight
                    diff_text = f" ({'+' if diff > 0 else ''}{diff:.1f} кг)"
                else:
                    diff_text = ""

                await message.answer(
                    f"{Emoji.CHECK} Вес записан: <b>{weight} кг</b>{diff_text}"
                )
            else:
                await message.answer(f"{Emoji.WARNING} Сначала создай профиль: /start")

    except ValueError:
        await message.answer(
            f"{Emoji.WARNING} Неверный формат. Используй:\n"
            f"<code>/weight 80.5</code>"
        )


@router.message(Command("water"))
async def cmd_water(message: Message):
    """Log water intake"""
    await message.answer(
        f"{Emoji.WATER} +250мл воды записано!\n\n"
        f"Сегодня: 250мл / 3000мл\n\n"
        f"<i>Функция в разработке</i>"
    )
