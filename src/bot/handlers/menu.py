"""
Menu navigation handlers
"""
from aiogram import Router, F
from aiogram.types import CallbackQuery
from aiogram.fsm.context import FSMContext

from src.config import Emoji
from src.database.session import db_manager
from src.database.repositories import UserRepository, AchievementRepository
from src.bot.keyboards import (
    MainMenuKeyboard, ProgressKeyboards, SettingsKeyboards, CommonKeyboards
)

router = Router(name="menu")


@router.callback_query(F.data == "menu:back")
async def back_to_menu(callback: CallbackQuery, state: FSMContext):
    """Return to main menu"""
    await state.clear()
    await callback.message.edit_text(
        f"{Emoji.TARGET} <b>Главное меню</b>\n\n"
        f"Выбери, что хочешь сделать:",
        reply_markup=MainMenuKeyboard.get()
    )
    await callback.answer()


@router.callback_query(F.data == "menu:nutrition")
async def menu_nutrition(callback: CallbackQuery):
    """Nutrition section"""
    await callback.message.edit_text(
        f"""
{Emoji.FOOD} <b>Питание</b>

{Emoji.WATER} <b>Вода сегодня:</b> 0 / 3 л

{Emoji.TARGET} <b>Цели на сегодня:</b>
• Белок: ~150г
• Клетчатка: 30-40г
• Вода: 3+ литра

{Emoji.BRAIN} <b>Рекомендации:</b>
• Белок после тренировки (в течение часа)
• Клетчатка важна для твоего здоровья
• Пей воду равномерно в течение дня

<i>Скоро: детальный трекинг питания!</i>
""",
        reply_markup=CommonKeyboards.back_to_menu()
    )
    await callback.answer()


@router.callback_query(F.data == "menu:recovery")
async def menu_recovery(callback: CallbackQuery):
    """Recovery section"""
    await callback.message.edit_text(
        f"""
{Emoji.SLEEP} <b>Восстановление</b>

{Emoji.MOON} <b>Рекомендации на сегодня:</b>

1. {Emoji.WATER} <b>Гидратация</b>
   Выпей минимум 3 литра воды

2. {Emoji.FOOD} <b>Питание</b>
   Белок в каждом приёме пищи

3. {Emoji.SLEEP} <b>Сон</b>
   Цель: 7-8 часов качественного сна

4. {Emoji.MUSCLE} <b>Растяжка</b>
   10-15 минут перед сном

{Emoji.HEARTBEAT} <b>Для твоих особенностей:</b>
• Мягкая растяжка для снижения спастичности
• Тёплый душ для расслабления мышц
• Магний перед сном (если согласовано с врачом)

<i>Восстановление = рост!</i>
""",
        reply_markup=CommonKeyboards.back_to_menu()
    )
    await callback.answer()


@router.callback_query(F.data == "menu:achievements")
async def menu_achievements(callback: CallbackQuery):
    """Show achievements"""
    async with db_manager.session() as session:
        user_repo = UserRepository(session)
        achievement_repo = AchievementRepository(session)

        user = await user_repo.get_by_telegram_id(callback.from_user.id)

        if user:
            achievements = await achievement_repo.get_user_achievements(user.id)

            if achievements:
                text = f"{Emoji.TROPHY} <b>Твои достижения</b>\n\n"
                for a in achievements[:10]:  # Show last 10
                    text += f"{a.icon} <b>{a.name}</b>\n"
                    text += f"   <i>{a.description}</i>\n\n"
            else:
                text = f"""
{Emoji.TROPHY} <b>Достижения</b>

У тебя пока нет достижений, но скоро будут!

{Emoji.TARGET} <b>Следующие цели:</b>
• {Emoji.MUSCLE} Первая тренировка
• {Emoji.FIRE} 7 дней подряд
• {Emoji.STAR} Первый личный рекорд
• {Emoji.MEDAL} Месяц тренировок

<i>Начни тренироваться и собирай награды!</i>
"""
        else:
            text = f"{Emoji.WARNING} Профиль не найден"

    await callback.message.edit_text(text, reply_markup=CommonKeyboards.back_to_menu())
    await callback.answer()


@router.callback_query(F.data == "menu:settings")
async def menu_settings(callback: CallbackQuery):
    """Settings menu"""
    await callback.message.edit_text(
        f"{Emoji.GEAR} <b>Настройки</b>\n\n"
        f"Что хочешь изменить?",
        reply_markup=SettingsKeyboards.settings_menu()
    )
    await callback.answer()


@router.callback_query(F.data == "settings:profile")
async def settings_profile(callback: CallbackQuery):
    """Profile settings"""
    async with db_manager.session() as session:
        user_repo = UserRepository(session)
        user = await user_repo.get_by_telegram_id(callback.from_user.id)

        if user:
            training = user.training_profile
            text = f"""
{Emoji.PENCIL} <b>Твой профиль</b>

{Emoji.TARGET} <b>Тренировки:</b>
• Цель: {training.primary_goal if training else 'Не указано'}
• Дней в неделю: {training.available_days_per_week if training else '?'}
• Длительность: {training.session_duration_minutes if training else '?'} мин

{Emoji.CHART} <b>Статистика:</b>
• Тренировок: {user.training_days_completed}
• Текущий стрик: {user.current_streak} дней
• Лучший стрик: {user.longest_streak} дней
• Фаза: {user.current_phase}
• Неделя: {user.current_week}

<i>Для изменения профиля напиши /start</i>
"""
        else:
            text = f"{Emoji.WARNING} Профиль не найден"

    await callback.message.edit_text(text, reply_markup=CommonKeyboards.back_to_menu())
    await callback.answer()


@router.callback_query(F.data == "settings:medical")
async def settings_medical(callback: CallbackQuery):
    """Medical settings"""
    async with db_manager.session() as session:
        user_repo = UserRepository(session)
        user = await user_repo.get_by_telegram_id(callback.from_user.id)

        if user and user.medical_profile:
            med = user.medical_profile
            text = f"""
{Emoji.HEARTBEAT} <b>Медицинский профиль</b>

<b>Состояния:</b>
• ДЦП: {'Да' if med.has_cerebral_palsy else 'Нет'}
• Сосуды: {'Да' if med.has_vascular_issues else 'Нет'}
• Геморрой: {'Да' if med.has_hemorrhoids else 'Нет'}

<b>Ограничения:</b>
• Макс. RPE: {med.max_rpe}
• Контроль дыхания: {'Да' if med.requires_breathing_cues else 'Нет'}
• Поддержка баланса: {'Да' if med.requires_balance_support else 'Нет'}

{Emoji.WARNING} <i>Изменения медицинского профиля
влияют на все рекомендации и упражнения.</i>
"""
        else:
            text = f"{Emoji.WARNING} Медицинский профиль не найден"

    await callback.message.edit_text(text, reply_markup=CommonKeyboards.back_to_menu())
    await callback.answer()


@router.callback_query(F.data == "settings:notifications")
async def settings_notifications(callback: CallbackQuery):
    """Notification settings"""
    await callback.message.edit_text(
        f"""
{Emoji.BELL} <b>Уведомления</b>

{Emoji.SUN} Утренний чек-ин: 08:00
{Emoji.MUSCLE} Напоминание о тренировке: 18:00
{Emoji.MOON} Вечернее напоминание: 22:00

<i>Скоро: настройка времени уведомлений</i>
""",
        reply_markup=CommonKeyboards.back_to_menu()
    )
    await callback.answer()


@router.callback_query(F.data == "settings:schedule")
async def settings_schedule(callback: CallbackQuery):
    """Schedule settings"""
    await callback.message.edit_text(
        f"""
{Emoji.CALENDAR} <b>Расписание</b>

<b>Текущий план:</b>
• Пн, Ср, Пт — тренировки
• Вт, Чт, Сб — восстановление
• Вс — отдых

<i>Скоро: гибкая настройка расписания</i>
""",
        reply_markup=CommonKeyboards.back_to_menu()
    )
    await callback.answer()
