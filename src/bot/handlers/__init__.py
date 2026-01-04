from .start import router as start_router
from .onboarding import router as onboarding_router
from .checkin import router as checkin_router
from .workout import router as workout_router
from .menu import router as menu_router
from .coach import router as coach_router
from .progress import router as progress_router

from aiogram import Dispatcher


def register_all_handlers(dp: Dispatcher):
    """Register all handlers"""
    dp.include_router(start_router)
    dp.include_router(onboarding_router)
    dp.include_router(checkin_router)
    dp.include_router(workout_router)
    dp.include_router(menu_router)
    dp.include_router(coach_router)
    dp.include_router(progress_router)
