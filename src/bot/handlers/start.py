"""
Start and welcome handlers
"""
from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext

from src.config import Emoji, Messages
from src.database.session import db_manager
from src.database.repositories import UserRepository
from src.bot.keyboards import MainMenuKeyboard, OnboardingKeyboards

router = Router(name="start")


@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    """Handle /start command"""
    await state.clear()

    async with db_manager.session() as session:
        user_repo = UserRepository(session)
        user, is_new = await user_repo.get_or_create(
            telegram_id=message.from_user.id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
            last_name=message.from_user.last_name,
        )

        if is_new or not user.onboarding_complete:
            # New user - start onboarding
            await message.answer(
                Messages.WELCOME,
                reply_markup=OnboardingKeyboards.start_onboarding()
            )
        else:
            # Returning user - show main menu
            name = user.first_name or "Атлет"
            streak_text = ""
            if user.current_streak > 0:
                streak_text = f"\n{Emoji.FIRE} Стрик: {user.current_streak} дней!"

            await message.answer(
                f"{Emoji.WAVE} С возвращением, <b>{name}</b>!{streak_text}\n\n"
                f"Что будем делать сегодня?",
                reply_markup=MainMenuKeyboard.get()
            )


@router.message(Command("menu"))
async def cmd_menu(message: Message, state: FSMContext):
    """Show main menu"""
    await state.clear()
    await message.answer(
        f"{Emoji.TARGET} <b>Главное меню</b>\n\n"
        f"Выбери, что хочешь сделать:",
        reply_markup=MainMenuKeyboard.get()
    )


@router.message(Command("help"))
async def cmd_help(message: Message):
    """Show help message"""
    help_text = f"""
{Emoji.BOOK} <b>Справка по командам</b>

<b>Основные команды:</b>
/start - Начать работу с ботом
/menu - Главное меню
/workout - Сегодняшняя тренировка
/checkin - Утренний чек-ин
/progress - Мой прогресс
/coach - Задать вопрос тренеру
/settings - Настройки

<b>Быстрые действия:</b>
/water - Записать воду
/weight [кг] - Записать вес

<b>Нужна помощь?</b>
Просто напиши мне сообщение, и я постараюсь помочь!
Я понимаю естественный язык {Emoji.BRAIN}
"""
    await message.answer(help_text)


@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext):
    """Cancel current operation"""
    current_state = await state.get_state()
    if current_state is None:
        await message.answer(
            f"{Emoji.THINKING} Нечего отменять. Что хочешь сделать?",
            reply_markup=MainMenuKeyboard.get()
        )
        return

    await state.clear()
    await message.answer(
        f"{Emoji.CHECK} Действие отменено.\n\n"
        f"Что делаем дальше?",
        reply_markup=MainMenuKeyboard.get()
    )


@router.callback_query(F.data == "action:cancel")
async def callback_cancel(callback: CallbackQuery, state: FSMContext):
    """Cancel via callback"""
    await state.clear()
    await callback.message.edit_text(
        f"{Emoji.CHECK} Действие отменено.\n\n"
        f"Что делаем дальше?",
        reply_markup=MainMenuKeyboard.get()
    )
    await callback.answer()
