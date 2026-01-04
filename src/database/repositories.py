"""
Database repositories for data access
"""
from datetime import date, datetime, timedelta
from typing import Optional, List

from sqlalchemy import select, and_, desc, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from .models import (
    User, MedicalProfile, TrainingProfile, Workout, WorkoutExercise,
    Exercise, DailyCheckIn, ProgressRecord, Achievement, Message
)


class UserRepository:
    """Repository for User operations"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_telegram_id(self, telegram_id: int) -> Optional[User]:
        """Get user by Telegram ID with all profiles loaded"""
        result = await self.session.execute(
            select(User)
            .options(
                selectinload(User.medical_profile),
                selectinload(User.training_profile)
            )
            .where(User.telegram_id == telegram_id)
        )
        return result.scalar_one_or_none()

    async def create(self, telegram_id: int, username: str = None,
                     first_name: str = None, last_name: str = None) -> User:
        """Create new user with empty profiles"""
        user = User(
            telegram_id=telegram_id,
            username=username,
            first_name=first_name,
            last_name=last_name,
        )
        self.session.add(user)
        await self.session.flush()

        # Create empty profiles
        medical_profile = MedicalProfile(user_id=user.id)
        training_profile = TrainingProfile(user_id=user.id)
        self.session.add(medical_profile)
        self.session.add(training_profile)
        await self.session.flush()

        user.medical_profile = medical_profile
        user.training_profile = training_profile

        return user

    async def get_or_create(self, telegram_id: int, **kwargs) -> tuple[User, bool]:
        """Get existing user or create new one"""
        user = await self.get_by_telegram_id(telegram_id)
        if user:
            # Update last active
            user.last_active_at = datetime.utcnow()
            return user, False
        return await self.create(telegram_id, **kwargs), True

    async def update_onboarding_step(self, user: User, step: int):
        """Update onboarding progress"""
        user.onboarding_step = step
        if step >= 10:  # Onboarding complete
            user.onboarding_complete = True

    async def complete_onboarding(self, user: User):
        """Mark onboarding as complete"""
        user.onboarding_complete = True
        user.onboarding_step = 100

    async def update_streak(self, user: User, completed_workout: bool = True):
        """Update training streak"""
        if completed_workout:
            user.current_streak += 1
            user.training_days_completed += 1
            if user.current_streak > user.longest_streak:
                user.longest_streak = user.current_streak
        else:
            # Check if streak should be broken
            pass  # Logic depends on your streak rules


class MedicalRepository:
    """Repository for Medical Profile operations"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def update_conditions(self, profile: MedicalProfile, **conditions):
        """Update medical conditions"""
        for key, value in conditions.items():
            if hasattr(profile, key):
                setattr(profile, key, value)

        # Recompute contraindications
        profile.compute_contraindications()

    async def get_user_restrictions(self, user_id: int) -> dict:
        """Get all exercise restrictions for user"""
        result = await self.session.execute(
            select(MedicalProfile).where(MedicalProfile.user_id == user_id)
        )
        profile = result.scalar_one_or_none()

        if not profile:
            return {"max_rpe": 10, "avoid": [], "cues": []}

        return {
            "max_rpe": profile.max_rpe,
            "avoid": profile.get_avoid_exercises(),
            "requires_breathing_cues": profile.requires_breathing_cues,
            "requires_balance_support": profile.requires_balance_support,
        }


class WorkoutRepository:
    """Repository for Workout operations"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_today(self, user_id: int) -> Optional[Workout]:
        """Get today's workout"""
        result = await self.session.execute(
            select(Workout)
            .options(selectinload(Workout.exercises).selectinload(WorkoutExercise.exercise))
            .where(
                and_(
                    Workout.user_id == user_id,
                    Workout.workout_date == date.today()
                )
            )
        )
        return result.scalar_one_or_none()

    async def create_workout(self, user_id: int, workout_type: str,
                             phase: str, week: int) -> Workout:
        """Create new workout"""
        # Count existing workouts
        result = await self.session.execute(
            select(func.count(Workout.id)).where(Workout.user_id == user_id)
        )
        count = result.scalar() or 0

        workout = Workout(
            user_id=user_id,
            workout_date=date.today(),
            workout_number=count + 1,
            week_number=week,
            day_of_week=date.today().weekday(),
            workout_type=workout_type,
            phase=phase,
        )
        self.session.add(workout)
        await self.session.flush()
        return workout

    async def add_exercise(self, workout: Workout, exercise: Exercise,
                           order: int, sets: int, reps: str,
                           weight: float = None, rpe: float = None) -> WorkoutExercise:
        """Add exercise to workout"""
        workout_exercise = WorkoutExercise(
            workout_id=workout.id,
            exercise_id=exercise.id,
            order_index=order,
            planned_sets=sets,
            planned_reps=reps,
            planned_weight_kg=weight,
            planned_rpe=rpe,
        )
        self.session.add(workout_exercise)
        return workout_exercise

    async def get_recent(self, user_id: int, days: int = 7) -> List[Workout]:
        """Get recent workouts"""
        since = date.today() - timedelta(days=days)
        result = await self.session.execute(
            select(Workout)
            .where(
                and_(
                    Workout.user_id == user_id,
                    Workout.workout_date >= since
                )
            )
            .order_by(desc(Workout.workout_date))
        )
        return list(result.scalars().all())

    async def get_completed_count(self, user_id: int, phase: str = None) -> int:
        """Get count of completed workouts"""
        query = select(func.count(Workout.id)).where(
            and_(
                Workout.user_id == user_id,
                Workout.status == "completed"
            )
        )
        if phase:
            query = query.where(Workout.phase == phase)
        result = await self.session.execute(query)
        return result.scalar() or 0


class ExerciseRepository:
    """Repository for Exercise operations"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_by_code(self, code: str) -> Optional[Exercise]:
        """Get exercise by code"""
        result = await self.session.execute(
            select(Exercise).where(Exercise.code == code)
        )
        return result.scalar_one_or_none()

    async def get_safe_exercises(self, medical_profile: MedicalProfile,
                                 category: str = None,
                                 muscle_group: str = None) -> List[Exercise]:
        """Get exercises safe for user's conditions"""
        query = select(Exercise).where(Exercise.is_active == True)

        if category:
            query = query.where(Exercise.category == category)

        result = await self.session.execute(query)
        exercises = result.scalars().all()

        # Filter by safety
        safe = [ex for ex in exercises if ex.is_safe_for(medical_profile)]

        if muscle_group:
            safe = [ex for ex in safe if muscle_group in ex.get_primary_muscles()]

        return safe

    async def get_exercise_count(self) -> int:
        """Get total exercise count"""
        result = await self.session.execute(
            select(func.count(Exercise.id))
        )
        return result.scalar() or 0


class CheckInRepository:
    """Repository for Daily Check-in operations"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_today(self, user_id: int) -> Optional[DailyCheckIn]:
        """Get today's check-in"""
        result = await self.session.execute(
            select(DailyCheckIn).where(
                and_(
                    DailyCheckIn.user_id == user_id,
                    DailyCheckIn.check_date == date.today()
                )
            )
        )
        return result.scalar_one_or_none()

    async def create_or_update(self, user_id: int, **data) -> DailyCheckIn:
        """Create or update today's check-in"""
        checkin = await self.get_today(user_id)
        if not checkin:
            checkin = DailyCheckIn(user_id=user_id, check_date=date.today())
            self.session.add(checkin)

        for key, value in data.items():
            if hasattr(checkin, key):
                setattr(checkin, key, value)

        # Calculate readiness
        checkin.calculate_readiness()

        await self.session.flush()
        return checkin

    async def get_recent(self, user_id: int, days: int = 7) -> List[DailyCheckIn]:
        """Get recent check-ins"""
        since = date.today() - timedelta(days=days)
        result = await self.session.execute(
            select(DailyCheckIn)
            .where(
                and_(
                    DailyCheckIn.user_id == user_id,
                    DailyCheckIn.check_date >= since
                )
            )
            .order_by(desc(DailyCheckIn.check_date))
        )
        return list(result.scalars().all())

    async def get_averages(self, user_id: int, days: int = 7) -> dict:
        """Get average metrics for period"""
        checkins = await self.get_recent(user_id, days)
        if not checkins:
            return {}

        return {
            "avg_sleep": sum(c.sleep_quality or 0 for c in checkins) / len(checkins),
            "avg_energy": sum(c.energy_level or 0 for c in checkins) / len(checkins),
            "avg_stress": sum(c.stress_level or 0 for c in checkins) / len(checkins),
            "avg_readiness": sum(c.readiness_score or 0 for c in checkins) / len(checkins),
        }


class ProgressRepository:
    """Repository for Progress tracking"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def record_lift(self, user_id: int, exercise_code: str,
                          weight: float, reps: int) -> ProgressRecord:
        """Record a lift and check for PR"""
        # Calculate estimated 1RM (Brzycki formula)
        estimated_1rm = weight * (36 / (37 - reps)) if reps < 37 else weight

        # Check if it's a PR
        result = await self.session.execute(
            select(func.max(ProgressRecord.estimated_1rm))
            .where(
                and_(
                    ProgressRecord.user_id == user_id,
                    ProgressRecord.exercise_code == exercise_code
                )
            )
        )
        prev_max = result.scalar() or 0
        is_pb = estimated_1rm > prev_max

        record = ProgressRecord(
            user_id=user_id,
            record_date=date.today(),
            record_type="strength",
            exercise_code=exercise_code,
            weight_kg=weight,
            reps=reps,
            estimated_1rm=estimated_1rm,
            is_personal_best=is_pb,
        )
        self.session.add(record)
        return record

    async def get_personal_bests(self, user_id: int) -> List[ProgressRecord]:
        """Get all personal bests"""
        result = await self.session.execute(
            select(ProgressRecord)
            .where(
                and_(
                    ProgressRecord.user_id == user_id,
                    ProgressRecord.is_personal_best == True
                )
            )
            .order_by(desc(ProgressRecord.record_date))
        )
        return list(result.scalars().all())


class AchievementRepository:
    """Repository for Achievements"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def has_achievement(self, user_id: int, code: str) -> bool:
        """Check if user has achievement"""
        result = await self.session.execute(
            select(Achievement).where(
                and_(
                    Achievement.user_id == user_id,
                    Achievement.code == code
                )
            )
        )
        return result.scalar_one_or_none() is not None

    async def grant(self, user_id: int, code: str, name: str,
                    description: str, icon: str) -> Optional[Achievement]:
        """Grant achievement if not already earned"""
        if await self.has_achievement(user_id, code):
            return None

        achievement = Achievement(
            user_id=user_id,
            code=code,
            name=name,
            description=description,
            icon=icon,
        )
        self.session.add(achievement)
        return achievement

    async def get_user_achievements(self, user_id: int) -> List[Achievement]:
        """Get all user achievements"""
        result = await self.session.execute(
            select(Achievement)
            .where(Achievement.user_id == user_id)
            .order_by(desc(Achievement.earned_at))
        )
        return list(result.scalars().all())

    async def get_unnotified(self, user_id: int) -> List[Achievement]:
        """Get achievements not yet notified"""
        result = await self.session.execute(
            select(Achievement)
            .where(
                and_(
                    Achievement.user_id == user_id,
                    Achievement.notified == False
                )
            )
        )
        return list(result.scalars().all())


class MessageRepository:
    """Repository for conversation history"""

    def __init__(self, session: AsyncSession):
        self.session = session

    async def add(self, user_id: int, role: str, content: str,
                  message_type: str = "chat") -> Message:
        """Add message to history"""
        message = Message(
            user_id=user_id,
            role=role,
            content=content,
            message_type=message_type,
        )
        self.session.add(message)
        return message

    async def get_recent(self, user_id: int, limit: int = 20,
                         message_type: str = None) -> List[Message]:
        """Get recent messages for context"""
        query = select(Message).where(Message.user_id == user_id)

        if message_type:
            query = query.where(Message.message_type == message_type)

        query = query.order_by(desc(Message.created_at)).limit(limit)

        result = await self.session.execute(query)
        messages = list(result.scalars().all())
        return list(reversed(messages))  # Return in chronological order
