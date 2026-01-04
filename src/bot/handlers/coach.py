"""
AI Coach chat handlers
"""
from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.context import FSMContext
from aiogram.filters import Command

from src.config import Emoji
from src.database.session import db_manager
from src.database.repositories import UserRepository, MessageRepository
from src.ai.coach import ai_coach
from src.bot.states import ChatStates
from src.bot.keyboards import MainMenuKeyboard, CommonKeyboards

router = Router(name="coach")


@router.message(Command("coach"))
async def cmd_coach(message: Message, state: FSMContext):
    """Start chat with coach"""
    await start_coach_chat(message, state)


@router.callback_query(F.data == "menu:coach")
async def callback_coach(callback: CallbackQuery, state: FSMContext):
    """Start coach chat from menu"""
    await callback.answer()
    await start_coach_chat(callback.message, state, edit=True)


async def start_coach_chat(message: Message, state: FSMContext, edit: bool = False):
    """Start conversation with AI coach"""
    text = f"""
{Emoji.BRAIN} <b>Чат с тренером</b>

Привет! Я твой AI-тренер. Можешь спросить меня о:

{Emoji.MUSCLE} Технике упражнений
{Emoji.CHART} Твоём прогрессе
{Emoji.FOOD} Питании и восстановлении
{Emoji.HEARTBEAT} Особенностях тренировок с учётом здоровья
{Emoji.TARGET} Постановке целей
{Emoji.THINKING} Любых вопросах о тренировках

<i>Просто напиши свой вопрос!</i>
"""

    if edit:
        await message.edit_text(text, reply_markup=CommonKeyboards.back_to_menu())
    else:
        await message.answer(text, reply_markup=CommonKeyboards.back_to_menu())

    await state.set_state(ChatStates.chatting)


@router.message(ChatStates.chatting)
async def process_coach_message(message: Message, state: FSMContext):
    """Process message to coach"""
    user_message = message.text

    # Show typing
    await message.answer(f"{Emoji.THINKING} Думаю...")

    async with db_manager.session() as session:
        user_repo = UserRepository(session)
        message_repo = MessageRepository(session)

        user = await user_repo.get_by_telegram_id(message.from_user.id)

        if user:
            # Save user message
            await message_repo.add(user.id, "user", user_message, "chat")

            # Get conversation history
            history = await message_repo.get_recent(user.id, limit=10, message_type="chat")
            conversation = [{"role": m.role, "content": m.content} for m in history]

            # Get AI response
            try:
                response = await ai_coach.chat(user, user_message, conversation)
            except Exception as e:
                response = (
                    f"Извини, произошла ошибка при обработке запроса. "
                    f"Попробуй ещё раз или задай вопрос по-другому."
                )

            # Save AI response
            await message_repo.add(user.id, "assistant", response, "chat")

            await message.answer(
                f"{Emoji.BRAIN} {response}",
                reply_markup=CommonKeyboards.back_to_menu()
            )
        else:
            await message.answer(
                f"{Emoji.WARNING} Сначала заверши настройку профиля: /start",
                reply_markup=CommonKeyboards.back_to_menu()
            )


# Handle free-form messages when not in specific state
@router.message(F.text & ~F.text.startswith("/"))
async def handle_free_message(message: Message, state: FSMContext):
    """Handle messages outside of specific flows"""
    current_state = await state.get_state()

    # If already in a state, don't intercept
    if current_state:
        return

    # Analyze intent and respond
    text = message.text.lower()

    # Quick intents
    if any(word in text for word in ['привет', 'здравствуй', 'хай', 'hello']):
        async with db_manager.session() as session:
            user_repo = UserRepository(session)
            user = await user_repo.get_by_telegram_id(message.from_user.id)
            name = user.first_name if user else "Атлет"

        await message.answer(
            f"{Emoji.WAVE} Привет, {name}! Чем могу помочь?",
            reply_markup=MainMenuKeyboard.get()
        )

    elif any(word in text for word in ['тренировка', 'workout', 'занятие']):
        await message.answer(
            f"{Emoji.MUSCLE} Хочешь начать тренировку?",
            reply_markup=MainMenuKeyboard.get()
        )

    elif any(word in text for word in ['устал', 'плохо', 'болит', 'боль']):
        await message.answer(
            f"{Emoji.HEART} Понимаю. Если плохо себя чувствуешь — "
            f"отдых важнее тренировки.\n\n"
            f"Сделай чек-ин, чтобы я понял твоё состояние.",
            reply_markup=MainMenuKeyboard.get()
        )

    elif any(word in text for word in ['спасибо', 'thanks', 'благодарю']):
        await message.answer(
            f"{Emoji.HEART} Всегда рад помочь! "
            f"Продолжай в том же духе! {Emoji.MUSCLE}"
        )

    elif any(word in text for word in ['помощь', 'help', 'команды']):
        await message.answer(
            f"{Emoji.BOOK} Вот что я умею:\n\n"
            f"/menu — главное меню\n"
            f"/workout — тренировка\n"
            f"/checkin — чек-ин\n"
            f"/coach — поговорить с тренером\n"
            f"/progress — твой прогресс\n"
            f"/help — справка"
        )

    else:
        # Default: treat as question to coach
        await message.answer(
            f"{Emoji.THINKING} Хочешь задать вопрос тренеру?\n\n"
            f"Используй /coach для беседы с AI-тренером,\n"
            f"или /menu для главного меню.",
            reply_markup=MainMenuKeyboard.get()
        )
