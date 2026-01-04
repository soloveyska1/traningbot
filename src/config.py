"""
Configuration settings for AI Fitness Coach Bot
"""
import os
from dataclasses import dataclass
from typing import Optional


@dataclass
class BotConfig:
    """Telegram Bot Configuration"""
    token: str = "8493392297:AAErpJSYEzG_tW9d96-iOHP8CXQHK-9llTY"
    admin_ids: list[int] = None

    def __post_init__(self):
        if self.admin_ids is None:
            self.admin_ids = []


@dataclass
class DatabaseConfig:
    """Database Configuration"""
    url: str = "sqlite+aiosqlite:///data/coach.db"
    echo: bool = False


@dataclass
class AIConfig:
    """AI/Claude Configuration"""
    api_key: Optional[str] = None
    model: str = "claude-sonnet-4-20250514"
    max_tokens: int = 4096

    def __post_init__(self):
        self.api_key = os.getenv("ANTHROPIC_API_KEY", self.api_key)


@dataclass
class AppConfig:
    """Main Application Configuration"""
    bot: BotConfig = None
    database: DatabaseConfig = None
    ai: AIConfig = None
    debug: bool = True
    timezone: str = "Europe/Moscow"

    def __post_init__(self):
        if self.bot is None:
            self.bot = BotConfig()
        if self.database is None:
            self.database = DatabaseConfig()
        if self.ai is None:
            self.ai = AIConfig()


# Global config instance
config = AppConfig()


# Emoji constants for beautiful UI
class Emoji:
    # Status
    CHECK = "✅"
    CROSS = "❌"
    WARNING = "⚠️"
    FIRE = "🔥"
    STAR = "⭐"
    TROPHY = "🏆"
    MEDAL = "🏅"

    # Fitness
    MUSCLE = "💪"
    RUNNING = "🏃"
    WEIGHT = "🏋️"
    HEART = "❤️"
    HEARTBEAT = "💓"

    # Body & Health
    BRAIN = "🧠"
    SLEEP = "😴"
    ENERGY = "⚡"
    WATER = "💧"
    FOOD = "🍽️"
    PILL = "💊"

    # Time & Progress
    CLOCK = "⏰"
    CALENDAR = "📅"
    CHART = "📊"
    TARGET = "🎯"
    ROCKET = "🚀"

    # Communication
    WAVE = "👋"
    THUMBS_UP = "👍"
    CLAP = "👏"
    PRAY = "🙏"
    THINKING = "🤔"

    # Nature
    SUN = "☀️"
    MOON = "🌙"
    SUNRISE = "🌅"

    # UI
    ARROW_RIGHT = "➡️"
    ARROW_LEFT = "⬅️"
    ARROW_UP = "⬆️"
    ARROW_DOWN = "⬇️"
    POINT_RIGHT = "👉"
    SPARKLES = "✨"
    GEAR = "⚙️"
    PENCIL = "✏️"
    BOOK = "📖"
    BELL = "🔔"
    LOCK = "🔒"


# Text constants
class Messages:
    WELCOME = f"""
{Emoji.WAVE} <b>Добро пожаловать в AI Fitness Coach!</b>

Я — твой персональный тренер, наставник и мотиватор.
Не просто приложение, а умный помощник, который:

{Emoji.BRAIN} Понимает твои особенности здоровья
{Emoji.TARGET} Создаёт персонализированные программы
{Emoji.CHART} Отслеживает прогресс и адаптируется
{Emoji.HEART} Заботится о безопасности
{Emoji.FIRE} Мотивирует и поддерживает

<i>Давай начнём с знакомства!</i>
"""

    ONBOARDING_START = f"""
{Emoji.PENCIL} <b>Настройка профиля</b>

Чтобы я мог создать идеальную программу именно для тебя,
мне нужно узнать о тебе побольше.

Это займёт около 5-7 минут, но результат того стоит!
Каждый вопрос важен для твоей безопасности и эффективности.
"""

    PROFILE_COMPLETE = f"""
{Emoji.CHECK} <b>Профиль настроен!</b>

Теперь я знаю о тебе достаточно, чтобы создать
по-настоящему персонализированную программу.

{Emoji.SPARKLES} Твой путь к силе начинается!
"""
