"""
Bot initialization and configuration
"""
from aiogram import Bot, Dispatcher
from aiogram.enums import ParseMode
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.client.default import DefaultBotProperties

from src.config import config

# Initialize bot with HTML parse mode
bot = Bot(
    token=config.bot.token,
    default=DefaultBotProperties(parse_mode=ParseMode.HTML)
)

# Initialize dispatcher with FSM storage
storage = MemoryStorage()
dp = Dispatcher(storage=storage)
