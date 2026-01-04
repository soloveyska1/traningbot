#!/usr/bin/env python3
"""
AI Fitness Coach Bot - Main Entry Point

Personal training bot with:
- Medical condition awareness (CP, vascular issues, hemorrhoids)
- AI-powered workout generation
- Progress tracking
- Personalized coaching
"""
import asyncio
import logging
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from aiogram import Bot
from aiogram.types import BotCommand

from src.config import config
from src.database.session import db_manager
from src.database.seed import seed_exercises
from src.bot.bot import bot, dp
from src.bot.handlers import register_all_handlers

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
    ]
)
logger = logging.getLogger(__name__)


async def set_commands(bot: Bot):
    """Set bot commands for menu"""
    commands = [
        BotCommand(command="start", description="Начать работу с ботом"),
        BotCommand(command="menu", description="Главное меню"),
        BotCommand(command="workout", description="Сегодняшняя тренировка"),
        BotCommand(command="checkin", description="Утренний чек-ин"),
        BotCommand(command="progress", description="Мой прогресс"),
        BotCommand(command="coach", description="Чат с тренером"),
        BotCommand(command="help", description="Справка"),
        BotCommand(command="cancel", description="Отменить действие"),
    ]
    await bot.set_my_commands(commands)


async def on_startup():
    """Startup actions"""
    logger.info("Starting AI Fitness Coach Bot...")

    # Initialize database
    await db_manager.init()
    await db_manager.create_tables()
    logger.info("Database initialized")

    # Seed exercises
    async with db_manager.session() as session:
        await seed_exercises(session)
    logger.info("Exercises seeded")

    # Set bot commands
    await set_commands(bot)
    logger.info("Bot commands set")

    # Register handlers
    register_all_handlers(dp)
    logger.info("Handlers registered")

    logger.info("Bot is ready!")


async def on_shutdown():
    """Shutdown actions"""
    logger.info("Shutting down...")
    await db_manager.close()
    await bot.session.close()
    logger.info("Shutdown complete")


async def main():
    """Main function"""
    try:
        await on_startup()

        # Start polling
        logger.info("Starting polling...")
        await dp.start_polling(
            bot,
            allowed_updates=["message", "callback_query"],
            drop_pending_updates=True
        )
    finally:
        await on_shutdown()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        sys.exit(1)
