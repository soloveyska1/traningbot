"""
Database models for AI Fitness Coach
Comprehensive schema for personalized training with medical considerations
"""
from datetime import datetime, date
from typing import Optional, List
from enum import Enum
import json

from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime, Date,
    Text, ForeignKey, JSON, Enum as SQLEnum, UniqueConstraint
)
from sqlalchemy.orm import DeclarativeBase, relationship, Mapped, mapped_column
from sqlalchemy.sql import func


class Base(DeclarativeBase):
    """Base class for all models"""
    pass


# ============ ENUMS ============

class Gender(str, Enum):
    MALE = "male"
    FEMALE = "female"
    OTHER = "other"


class FitnessLevel(str, Enum):
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    RETURNING = "returning"  # For people returning after long break


class TrainingPhase(str, Enum):
    READAPTATION = "readaptation"      # Phase 1: Weeks 1-4
    BASE_BUILDING = "base_building"    # Phase 2: Weeks 5-12
    STRENGTH = "strength"              # Phase 3: Week 13+
    DELOAD = "deload"
    REST = "rest"


class WorkoutStatus(str, Enum):
    PLANNED = "planned"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    SKIPPED = "skipped"
    MODIFIED = "modified"


class ExerciseCategory(str, Enum):
    COMPOUND = "compound"
    ISOLATION = "isolation"
    MOBILITY = "mobility"
    COORDINATION = "coordination"
    CARDIO = "cardio"


class MuscleGroup(str, Enum):
    CHEST = "chest"
    BACK = "back"
    SHOULDERS = "shoulders"
    BICEPS = "biceps"
    TRICEPS = "triceps"
    FOREARMS = "forearms"
    CORE = "core"
    QUADS = "quads"
    HAMSTRINGS = "hamstrings"
    GLUTES = "glutes"
    CALVES = "calves"
    FULL_BODY = "full_body"


class SymptomSeverity(str, Enum):
    NONE = "none"
    MILD = "mild"
    MODERATE = "moderate"
    SEVERE = "severe"
    CRITICAL = "critical"


# ============ USER & PROFILE ============

class User(Base):
    """Main user model"""
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    telegram_id: Mapped[int] = mapped_column(Integer, unique=True, index=True)
    username: Mapped[Optional[str]] = mapped_column(String(100))
    first_name: Mapped[Optional[str]] = mapped_column(String(100))
    last_name: Mapped[Optional[str]] = mapped_column(String(100))

    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_premium: Mapped[bool] = mapped_column(Boolean, default=False)
    onboarding_complete: Mapped[bool] = mapped_column(Boolean, default=False)
    onboarding_step: Mapped[int] = mapped_column(Integer, default=0)

    # Preferences
    language: Mapped[str] = mapped_column(String(10), default="ru")
    timezone: Mapped[str] = mapped_column(String(50), default="Europe/Moscow")
    notification_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    morning_checkin_time: Mapped[Optional[str]] = mapped_column(String(5))  # HH:MM
    workout_reminder_time: Mapped[Optional[str]] = mapped_column(String(5))

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())
    last_active_at: Mapped[Optional[datetime]] = mapped_column(DateTime)

    # Current state
    current_phase: Mapped[str] = mapped_column(String(50), default=TrainingPhase.READAPTATION.value)
    current_week: Mapped[int] = mapped_column(Integer, default=1)
    training_days_completed: Mapped[int] = mapped_column(Integer, default=0)
    current_streak: Mapped[int] = mapped_column(Integer, default=0)
    longest_streak: Mapped[int] = mapped_column(Integer, default=0)

    # Relationships
    medical_profile: Mapped["MedicalProfile"] = relationship(back_populates="user", uselist=False, cascade="all, delete-orphan")
    training_profile: Mapped["TrainingProfile"] = relationship(back_populates="user", uselist=False, cascade="all, delete-orphan")
    workouts: Mapped[List["Workout"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    daily_checkins: Mapped[List["DailyCheckIn"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    progress_records: Mapped[List["ProgressRecord"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    achievements: Mapped[List["Achievement"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    messages: Mapped[List["Message"]] = relationship(back_populates="user", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User {self.telegram_id}: {self.first_name}>"


class MedicalProfile(Base):
    """Medical conditions and health information"""
    __tablename__ = "medical_profiles"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True)

    # Basic info
    birth_date: Mapped[Optional[date]] = mapped_column(Date)
    gender: Mapped[Optional[str]] = mapped_column(String(20))
    height_cm: Mapped[Optional[float]] = mapped_column(Float)
    weight_kg: Mapped[Optional[float]] = mapped_column(Float)
    target_weight_kg: Mapped[Optional[float]] = mapped_column(Float)

    # Medical conditions (critical for safety)
    has_cerebral_palsy: Mapped[bool] = mapped_column(Boolean, default=False)
    cp_severity: Mapped[Optional[str]] = mapped_column(String(50))  # mild, moderate, severe
    cp_affected_areas: Mapped[Optional[str]] = mapped_column(Text)  # JSON: ["legs", "coordination"]

    has_vascular_issues: Mapped[bool] = mapped_column(Boolean, default=False)
    vascular_details: Mapped[Optional[str]] = mapped_column(Text)  # neck vessels, etc.

    has_hemorrhoids: Mapped[bool] = mapped_column(Boolean, default=False)
    hemorrhoid_severity: Mapped[Optional[str]] = mapped_column(String(50))

    # Other conditions
    has_heart_condition: Mapped[bool] = mapped_column(Boolean, default=False)
    heart_condition_details: Mapped[Optional[str]] = mapped_column(Text)

    has_joint_issues: Mapped[bool] = mapped_column(Boolean, default=False)
    joint_issues_details: Mapped[Optional[str]] = mapped_column(Text)

    has_back_issues: Mapped[bool] = mapped_column(Boolean, default=False)
    back_issues_details: Mapped[Optional[str]] = mapped_column(Text)

    other_conditions: Mapped[Optional[str]] = mapped_column(Text)  # JSON array
    medications: Mapped[Optional[str]] = mapped_column(Text)  # JSON array
    allergies: Mapped[Optional[str]] = mapped_column(Text)

    # Baseline metrics
    resting_heart_rate: Mapped[Optional[int]] = mapped_column(Integer)
    blood_pressure_systolic: Mapped[Optional[int]] = mapped_column(Integer)
    blood_pressure_diastolic: Mapped[Optional[int]] = mapped_column(Integer)

    # Contraindications computed from conditions
    avoid_exercises: Mapped[Optional[str]] = mapped_column(Text)  # JSON array
    max_rpe: Mapped[int] = mapped_column(Integer, default=9)  # Maximum allowed RPE
    requires_breathing_cues: Mapped[bool] = mapped_column(Boolean, default=False)
    requires_balance_support: Mapped[bool] = mapped_column(Boolean, default=False)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationship
    user: Mapped["User"] = relationship(back_populates="medical_profile")

    def get_cp_areas(self) -> list:
        if self.cp_affected_areas:
            return json.loads(self.cp_affected_areas)
        return []

    def get_avoid_exercises(self) -> list:
        if self.avoid_exercises:
            return json.loads(self.avoid_exercises)
        return []

    def compute_contraindications(self):
        """Compute exercise restrictions based on conditions"""
        avoid = []
        max_rpe = 10

        if self.has_cerebral_palsy:
            avoid.extend(["olympic_lifts", "plyometrics", "single_leg_unsupported"])
            self.requires_balance_support = True

        if self.has_vascular_issues:
            avoid.extend(["inverted_positions", "heavy_overhead", "valsalva_required"])
            self.requires_breathing_cues = True
            max_rpe = min(max_rpe, 9)

        if self.has_hemorrhoids:
            avoid.extend(["heavy_squats", "heavy_deadlifts", "extreme_straining"])
            self.requires_breathing_cues = True
            max_rpe = min(max_rpe, 8)

        self.avoid_exercises = json.dumps(avoid)
        self.max_rpe = max_rpe


class TrainingProfile(Base):
    """Training preferences and history"""
    __tablename__ = "training_profiles"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), unique=True)

    # Experience
    fitness_level: Mapped[str] = mapped_column(String(50), default=FitnessLevel.RETURNING.value)
    years_training: Mapped[Optional[int]] = mapped_column(Integer)
    years_break: Mapped[Optional[int]] = mapped_column(Integer)
    previous_sports: Mapped[Optional[str]] = mapped_column(Text)  # JSON array

    # Specialization
    primary_goal: Mapped[Optional[str]] = mapped_column(String(100))  # strength, hypertrophy, health
    secondary_goals: Mapped[Optional[str]] = mapped_column(Text)  # JSON array
    focus_exercises: Mapped[Optional[str]] = mapped_column(Text)  # JSON: ["bench_press"]

    # Availability
    available_days_per_week: Mapped[int] = mapped_column(Integer, default=3)
    preferred_workout_days: Mapped[Optional[str]] = mapped_column(Text)  # JSON: ["mon", "wed", "fri"]
    session_duration_minutes: Mapped[int] = mapped_column(Integer, default=60)
    preferred_time: Mapped[Optional[str]] = mapped_column(String(20))  # morning, afternoon, evening

    # Equipment
    has_gym_access: Mapped[bool] = mapped_column(Boolean, default=True)
    home_equipment: Mapped[Optional[str]] = mapped_column(Text)  # JSON array
    available_equipment: Mapped[Optional[str]] = mapped_column(Text)  # JSON array

    # Current state
    estimated_bench_1rm: Mapped[Optional[float]] = mapped_column(Float)
    estimated_squat_1rm: Mapped[Optional[float]] = mapped_column(Float)
    estimated_deadlift_1rm: Mapped[Optional[float]] = mapped_column(Float)

    # Preferences
    exercise_preferences: Mapped[Optional[str]] = mapped_column(Text)  # JSON: likes/dislikes
    music_preference: Mapped[Optional[str]] = mapped_column(String(100))
    coaching_style: Mapped[str] = mapped_column(String(50), default="supportive")  # strict, supportive, minimal

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationship
    user: Mapped["User"] = relationship(back_populates="training_profile")


# ============ EXERCISES ============

class Exercise(Base):
    """Exercise library"""
    __tablename__ = "exercises"

    id: Mapped[int] = mapped_column(primary_key=True)
    code: Mapped[str] = mapped_column(String(50), unique=True)  # e.g., "BB_BENCH_PRESS"
    name_en: Mapped[str] = mapped_column(String(200))
    name_ru: Mapped[str] = mapped_column(String(200))
    description_ru: Mapped[Optional[str]] = mapped_column(Text)

    # Classification
    category: Mapped[str] = mapped_column(String(50))  # compound, isolation, etc.
    primary_muscles: Mapped[str] = mapped_column(Text)  # JSON array
    secondary_muscles: Mapped[Optional[str]] = mapped_column(Text)  # JSON array
    movement_pattern: Mapped[str] = mapped_column(String(50))  # push, pull, squat, hinge

    # Difficulty & Requirements
    difficulty: Mapped[int] = mapped_column(Integer, default=5)  # 1-10
    coordination_demand: Mapped[int] = mapped_column(Integer, default=5)  # 1-10
    balance_demand: Mapped[int] = mapped_column(Integer, default=3)  # 1-10
    equipment_required: Mapped[Optional[str]] = mapped_column(Text)  # JSON array

    # Contraindications
    contraindicated_for: Mapped[Optional[str]] = mapped_column(Text)  # JSON: conditions
    requires_spotter: Mapped[bool] = mapped_column(Boolean, default=False)
    valsalva_risk: Mapped[bool] = mapped_column(Boolean, default=False)
    inversion_risk: Mapped[bool] = mapped_column(Boolean, default=False)

    # Instructions
    setup_cues: Mapped[Optional[str]] = mapped_column(Text)  # JSON array of cues
    execution_cues: Mapped[Optional[str]] = mapped_column(Text)
    breathing_cues: Mapped[Optional[str]] = mapped_column(Text)
    common_mistakes: Mapped[Optional[str]] = mapped_column(Text)

    # Alternatives
    easier_alternative: Mapped[Optional[str]] = mapped_column(String(50))  # exercise code
    harder_alternative: Mapped[Optional[str]] = mapped_column(String(50))
    equipment_alternatives: Mapped[Optional[str]] = mapped_column(Text)  # JSON

    # Media
    video_url: Mapped[Optional[str]] = mapped_column(String(500))
    image_url: Mapped[Optional[str]] = mapped_column(String(500))

    # Status
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)

    def get_primary_muscles(self) -> list:
        return json.loads(self.primary_muscles) if self.primary_muscles else []

    def is_safe_for(self, medical_profile: MedicalProfile) -> bool:
        """Check if exercise is safe for user's conditions"""
        avoid_list = medical_profile.get_avoid_exercises()
        if self.contraindicated_for:
            conditions = json.loads(self.contraindicated_for)
            # Check each condition
            if medical_profile.has_cerebral_palsy and "cerebral_palsy" in conditions:
                return False
            if medical_profile.has_vascular_issues and "vascular_issues" in conditions:
                return False
            if self.valsalva_risk and medical_profile.requires_breathing_cues:
                return False
        return True


# ============ WORKOUTS ============

class Workout(Base):
    """Planned or completed workout session"""
    __tablename__ = "workouts"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))

    # Identification
    workout_date: Mapped[date] = mapped_column(Date)
    workout_number: Mapped[int] = mapped_column(Integer)  # Overall workout count
    week_number: Mapped[int] = mapped_column(Integer)
    day_of_week: Mapped[int] = mapped_column(Integer)  # 0=Monday

    # Type
    workout_type: Mapped[str] = mapped_column(String(50))  # push, pull, legs, full_body
    phase: Mapped[str] = mapped_column(String(50))
    focus_area: Mapped[Optional[str]] = mapped_column(String(100))

    # Status
    status: Mapped[str] = mapped_column(String(50), default=WorkoutStatus.PLANNED.value)
    started_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    completed_at: Mapped[Optional[datetime]] = mapped_column(DateTime)
    duration_minutes: Mapped[Optional[int]] = mapped_column(Integer)

    # Intensity
    planned_intensity: Mapped[Optional[float]] = mapped_column(Float)  # Target %
    actual_rpe: Mapped[Optional[float]] = mapped_column(Float)
    target_rpe: Mapped[Optional[float]] = mapped_column(Float)

    # Volume
    total_sets: Mapped[Optional[int]] = mapped_column(Integer)
    total_reps: Mapped[Optional[int]] = mapped_column(Integer)
    total_volume_kg: Mapped[Optional[float]] = mapped_column(Float)

    # Feedback
    user_rating: Mapped[Optional[int]] = mapped_column(Integer)  # 1-10
    difficulty_rating: Mapped[Optional[str]] = mapped_column(String(50))  # too_easy, just_right, too_hard
    notes: Mapped[Optional[str]] = mapped_column(Text)
    ai_feedback: Mapped[Optional[str]] = mapped_column(Text)

    # Medical monitoring
    pre_workout_symptoms: Mapped[Optional[str]] = mapped_column(Text)  # JSON
    post_workout_symptoms: Mapped[Optional[str]] = mapped_column(Text)  # JSON
    had_safety_alert: Mapped[bool] = mapped_column(Boolean, default=False)
    safety_alert_reason: Mapped[Optional[str]] = mapped_column(Text)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    user: Mapped["User"] = relationship(back_populates="workouts")
    exercises: Mapped[List["WorkoutExercise"]] = relationship(back_populates="workout", cascade="all, delete-orphan")

    __table_args__ = (
        UniqueConstraint('user_id', 'workout_date', name='unique_user_workout_date'),
    )


class WorkoutExercise(Base):
    """Individual exercise within a workout"""
    __tablename__ = "workout_exercises"

    id: Mapped[int] = mapped_column(primary_key=True)
    workout_id: Mapped[int] = mapped_column(ForeignKey("workouts.id"))
    exercise_id: Mapped[int] = mapped_column(ForeignKey("exercises.id"))

    # Order
    order_index: Mapped[int] = mapped_column(Integer)
    superset_group: Mapped[Optional[int]] = mapped_column(Integer)  # For supersets

    # Prescription
    planned_sets: Mapped[int] = mapped_column(Integer)
    planned_reps: Mapped[str] = mapped_column(String(20))  # "8-12" or "8"
    planned_weight_kg: Mapped[Optional[float]] = mapped_column(Float)
    planned_rpe: Mapped[Optional[float]] = mapped_column(Float)
    planned_tempo: Mapped[Optional[str]] = mapped_column(String(20))  # "3-1-1-0"
    planned_rest_seconds: Mapped[Optional[int]] = mapped_column(Integer)

    # Actual performance
    completed_sets: Mapped[Optional[int]] = mapped_column(Integer)
    set_details: Mapped[Optional[str]] = mapped_column(Text)  # JSON: [{reps: 10, weight: 50, rpe: 7}]

    # Status
    status: Mapped[str] = mapped_column(String(50), default="pending")
    skipped_reason: Mapped[Optional[str]] = mapped_column(Text)
    substituted_with: Mapped[Optional[int]] = mapped_column(Integer)  # exercise_id

    # Notes
    form_notes: Mapped[Optional[str]] = mapped_column(Text)
    pain_during: Mapped[bool] = mapped_column(Boolean, default=False)
    pain_location: Mapped[Optional[str]] = mapped_column(String(100))

    # Relationships
    workout: Mapped["Workout"] = relationship(back_populates="exercises")
    exercise: Mapped["Exercise"] = relationship()


# ============ DAILY TRACKING ============

class DailyCheckIn(Base):
    """Daily wellness check-in"""
    __tablename__ = "daily_checkins"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    check_date: Mapped[date] = mapped_column(Date)

    # Sleep
    sleep_duration_hours: Mapped[Optional[float]] = mapped_column(Float)
    sleep_quality: Mapped[Optional[int]] = mapped_column(Integer)  # 1-10
    wake_feeling: Mapped[Optional[str]] = mapped_column(String(50))  # refreshed, groggy, tired

    # Energy & Mood
    energy_level: Mapped[Optional[int]] = mapped_column(Integer)  # 1-10
    mood: Mapped[Optional[str]] = mapped_column(String(50))  # excited, calm, anxious, tired
    stress_level: Mapped[Optional[int]] = mapped_column(Integer)  # 1-10
    motivation_level: Mapped[Optional[int]] = mapped_column(Integer)  # 1-10

    # Physical state
    muscle_soreness: Mapped[Optional[int]] = mapped_column(Integer)  # 1-10
    soreness_locations: Mapped[Optional[str]] = mapped_column(Text)  # JSON array
    body_feeling: Mapped[Optional[str]] = mapped_column(String(50))  # stiff, fresh, sore, energized

    # Medical symptoms (condition-specific)
    spasticity_level: Mapped[Optional[int]] = mapped_column(Integer)  # 1-10, for CP
    coordination_feeling: Mapped[Optional[str]] = mapped_column(String(50))
    vascular_symptoms: Mapped[Optional[str]] = mapped_column(Text)  # JSON
    hemorrhoid_symptoms: Mapped[Optional[int]] = mapped_column(Integer)  # 1-10
    pain_locations: Mapped[Optional[str]] = mapped_column(Text)  # JSON: {location: severity}

    # Vitals (if tracked)
    resting_hr: Mapped[Optional[int]] = mapped_column(Integer)
    hrv: Mapped[Optional[float]] = mapped_column(Float)
    blood_pressure: Mapped[Optional[str]] = mapped_column(String(20))  # "120/80"
    weight_kg: Mapped[Optional[float]] = mapped_column(Float)

    # Nutrition
    hydration_liters: Mapped[Optional[float]] = mapped_column(Float)
    nutrition_quality: Mapped[Optional[int]] = mapped_column(Integer)  # 1-10
    protein_target_met: Mapped[Optional[bool]] = mapped_column(Boolean)
    fiber_intake: Mapped[Optional[int]] = mapped_column(Integer)  # grams

    # Computed readiness
    readiness_score: Mapped[Optional[float]] = mapped_column(Float)  # 0-100
    workout_recommendation: Mapped[Optional[str]] = mapped_column(String(50))  # full, modified, rest

    # AI response
    ai_analysis: Mapped[Optional[str]] = mapped_column(Text)
    ai_recommendations: Mapped[Optional[str]] = mapped_column(Text)

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationship
    user: Mapped["User"] = relationship(back_populates="daily_checkins")

    __table_args__ = (
        UniqueConstraint('user_id', 'check_date', name='unique_user_checkin_date'),
    )

    def calculate_readiness(self) -> float:
        """Calculate training readiness score (0-100)"""
        score = 100.0

        # Sleep impact (40% weight)
        if self.sleep_duration_hours:
            if self.sleep_duration_hours < 6:
                score -= 20
            elif self.sleep_duration_hours < 7:
                score -= 10
        if self.sleep_quality:
            if self.sleep_quality < 5:
                score -= 15
            elif self.sleep_quality < 7:
                score -= 5

        # Energy & Stress (20% weight)
        if self.energy_level and self.energy_level < 5:
            score -= 15
        if self.stress_level and self.stress_level > 7:
            score -= 10

        # Physical state (20% weight)
        if self.muscle_soreness and self.muscle_soreness > 7:
            score -= 15
        elif self.muscle_soreness and self.muscle_soreness > 5:
            score -= 5

        # Medical symptoms (20% weight - CRITICAL)
        if self.spasticity_level and self.spasticity_level > 6:
            score -= 20
        if self.hemorrhoid_symptoms and self.hemorrhoid_symptoms > 4:
            score -= 25
        if self.vascular_symptoms:
            score -= 20

        self.readiness_score = max(0, min(100, score))

        # Determine recommendation
        if self.readiness_score >= 80:
            self.workout_recommendation = "full"
        elif self.readiness_score >= 60:
            self.workout_recommendation = "modified"
        else:
            self.workout_recommendation = "rest"

        return self.readiness_score


# ============ PROGRESS TRACKING ============

class ProgressRecord(Base):
    """Track progress over time"""
    __tablename__ = "progress_records"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    record_date: Mapped[date] = mapped_column(Date)
    record_type: Mapped[str] = mapped_column(String(50))  # strength, body, wellness

    # Strength records
    exercise_code: Mapped[Optional[str]] = mapped_column(String(50))
    weight_kg: Mapped[Optional[float]] = mapped_column(Float)
    reps: Mapped[Optional[int]] = mapped_column(Integer)
    estimated_1rm: Mapped[Optional[float]] = mapped_column(Float)
    is_personal_best: Mapped[bool] = mapped_column(Boolean, default=False)

    # Body measurements
    body_weight_kg: Mapped[Optional[float]] = mapped_column(Float)
    body_fat_percent: Mapped[Optional[float]] = mapped_column(Float)
    chest_cm: Mapped[Optional[float]] = mapped_column(Float)
    waist_cm: Mapped[Optional[float]] = mapped_column(Float)
    arm_cm: Mapped[Optional[float]] = mapped_column(Float)

    # Wellness metrics
    avg_sleep_quality: Mapped[Optional[float]] = mapped_column(Float)
    avg_energy: Mapped[Optional[float]] = mapped_column(Float)
    avg_stress: Mapped[Optional[float]] = mapped_column(Float)
    consistency_percent: Mapped[Optional[float]] = mapped_column(Float)

    # Notes
    notes: Mapped[Optional[str]] = mapped_column(Text)
    photo_url: Mapped[Optional[str]] = mapped_column(String(500))

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    # Relationship
    user: Mapped["User"] = relationship(back_populates="progress_records")


class Achievement(Base):
    """Gamification achievements"""
    __tablename__ = "achievements"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))

    code: Mapped[str] = mapped_column(String(50))  # first_workout, week_streak_4, etc.
    name: Mapped[str] = mapped_column(String(200))
    description: Mapped[str] = mapped_column(Text)
    icon: Mapped[str] = mapped_column(String(10))  # Emoji

    earned_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    notified: Mapped[bool] = mapped_column(Boolean, default=False)

    # Relationship
    user: Mapped["User"] = relationship(back_populates="achievements")

    __table_args__ = (
        UniqueConstraint('user_id', 'code', name='unique_user_achievement'),
    )


# ============ CONVERSATION ============

class Message(Base):
    """Conversation history for AI context"""
    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"))

    role: Mapped[str] = mapped_column(String(20))  # user, assistant
    content: Mapped[str] = mapped_column(Text)
    message_type: Mapped[str] = mapped_column(String(50))  # chat, checkin, workout, feedback

    # Timestamps
    created_at: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())

    # Relationship
    user: Mapped["User"] = relationship(back_populates="messages")
