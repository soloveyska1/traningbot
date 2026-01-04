"""
FSM States for conversation flows
"""
from aiogram.fsm.state import State, StatesGroup


class OnboardingStates(StatesGroup):
    """States for onboarding flow"""
    # Basic info
    waiting_name = State()
    waiting_birth_year = State()
    waiting_gender = State()
    waiting_height = State()
    waiting_weight = State()

    # Medical conditions
    asking_cp = State()
    asking_cp_details = State()
    asking_vascular = State()
    asking_vascular_details = State()
    asking_hemorrhoids = State()
    asking_hemorrhoid_severity = State()
    asking_other_conditions = State()

    # Training background
    asking_experience = State()
    asking_break_duration = State()
    asking_primary_goal = State()
    asking_focus = State()

    # Availability
    asking_days_per_week = State()
    asking_session_duration = State()
    asking_equipment = State()

    # Confirmation
    confirming = State()


class CheckInStates(StatesGroup):
    """States for daily check-in"""
    asking_sleep_hours = State()
    asking_sleep_quality = State()
    asking_energy = State()
    asking_body_feeling = State()
    asking_stress = State()
    asking_symptoms = State()
    asking_spasticity = State()
    asking_hemorrhoid_symptoms = State()


class WorkoutStates(StatesGroup):
    """States for workout flow"""
    viewing_workout = State()
    doing_warmup = State()
    doing_exercise = State()
    logging_set = State()
    logging_rpe = State()
    workout_complete = State()
    logging_feedback = State()


class ChatStates(StatesGroup):
    """States for free chat with coach"""
    chatting = State()


class ProfileStates(StatesGroup):
    """States for profile editing"""
    editing_field = State()
    confirming_change = State()
