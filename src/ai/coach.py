"""
AI Coach - Main AI engine using Claude
"""
import json
import logging
from typing import Optional
import os

try:
    import anthropic
    HAS_ANTHROPIC = True
except ImportError:
    HAS_ANTHROPIC = False

from src.config import config
from src.database.models import User, MedicalProfile, TrainingProfile, DailyCheckIn
from .prompts import PromptBuilder, UserContext

logger = logging.getLogger(__name__)


class AICoach:
    """AI Coach powered by Claude"""

    def __init__(self):
        self.client = None
        self.model = config.ai.model

        if HAS_ANTHROPIC and config.ai.api_key:
            self.client = anthropic.Anthropic(api_key=config.ai.api_key)
            logger.info("AI Coach initialized with Claude API")
        else:
            logger.warning("AI Coach running in offline mode (no API key)")

    def _build_context(self, user: User, checkin: DailyCheckIn = None) -> UserContext:
        """Build user context for prompts"""
        medical = user.medical_profile
        training = user.training_profile

        ctx = UserContext(
            name=user.first_name or "Атлет",
            age=self._calculate_age(medical.birth_date) if medical and medical.birth_date else None,
            gender=medical.gender if medical else None,

            # Medical
            has_cp=medical.has_cerebral_palsy if medical else False,
            cp_details=medical.cp_affected_areas or "" if medical else "",
            has_vascular=medical.has_vascular_issues if medical else False,
            vascular_details=medical.vascular_details or "" if medical else "",
            has_hemorrhoids=medical.has_hemorrhoids if medical else False,
            hemorrhoid_severity=medical.hemorrhoid_severity or "не указано" if medical else "",
            max_rpe=medical.max_rpe if medical else 9,

            # Training
            fitness_level=training.fitness_level if training else "returning",
            years_experience=training.years_training or 0 if training else 0,
            years_break=training.years_break or 0 if training else 0,
            primary_goal=training.primary_goal or "strength" if training else "strength",
            focus_exercises=training.focus_exercises or "" if training else "",
            current_phase=user.current_phase,
            current_week=user.current_week,
            workouts_completed=user.training_days_completed,
        )

        # Add check-in data if available
        if checkin:
            ctx.readiness_score = checkin.readiness_score or 80
            ctx.sleep_quality = checkin.sleep_quality or 7
            ctx.energy_level = checkin.energy_level or 7
            ctx.stress_level = checkin.stress_level or 5
            ctx.spasticity_level = checkin.spasticity_level or 3
            ctx.hemorrhoid_symptoms = checkin.hemorrhoid_symptoms or 2

        return ctx

    def _calculate_age(self, birth_date) -> Optional[int]:
        """Calculate age from birth date"""
        if not birth_date:
            return None
        from datetime import date
        today = date.today()
        return today.year - birth_date.year - (
            (today.month, today.day) < (birth_date.month, birth_date.day)
        )

    async def _call_claude(self, system_prompt: str, user_message: str,
                           max_tokens: int = 1024) -> str:
        """Call Claude API"""
        if not self.client:
            return self._offline_response(user_message)

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                system=system_prompt,
                messages=[
                    {"role": "user", "content": user_message}
                ]
            )
            return response.content[0].text
        except Exception as e:
            logger.error(f"Claude API error: {e}")
            return self._offline_response(user_message)

    def _offline_response(self, context: str) -> str:
        """Fallback response when API is not available"""
        return (
            "Я сейчас работаю в автономном режиме. "
            "Базовые функции доступны, но персональные рекомендации "
            "будут доступны после подключения к AI."
        )

    async def analyze_morning_checkin(self, user: User, checkin: DailyCheckIn) -> str:
        """Analyze morning check-in and provide recommendations"""
        ctx = self._build_context(user, checkin)

        system_prompt = PromptBuilder.build_system_prompt(ctx)
        user_prompt = PromptBuilder.morning_checkin_prompt(ctx)

        response = await self._call_claude(system_prompt, user_prompt)
        return response

    async def generate_workout(self, user: User, workout_type: str,
                                checkin: DailyCheckIn = None,
                                equipment: list = None) -> dict:
        """Generate personalized workout"""
        ctx = self._build_context(user, checkin)

        system_prompt = PromptBuilder.build_system_prompt(ctx)
        user_prompt = PromptBuilder.workout_generation_prompt(ctx, workout_type, equipment)

        response = await self._call_claude(system_prompt, user_prompt, max_tokens=2048)

        # Try to parse JSON from response
        try:
            # Find JSON in response
            start = response.find('{')
            end = response.rfind('}') + 1
            if start >= 0 and end > start:
                json_str = response[start:end]
                return json.loads(json_str)
        except json.JSONDecodeError:
            logger.warning("Could not parse workout JSON, returning raw response")

        return {"raw_response": response}

    async def get_motivation(self, user: User, situation: str) -> str:
        """Get motivational message"""
        ctx = self._build_context(user)

        system_prompt = PromptBuilder.build_system_prompt(ctx)
        user_prompt = PromptBuilder.motivation_prompt(ctx, situation)

        return await self._call_claude(system_prompt, user_prompt, max_tokens=256)

    async def explain_exercise(self, user: User, exercise_name: str) -> str:
        """Explain exercise technique with user-specific modifications"""
        ctx = self._build_context(user)

        system_prompt = PromptBuilder.build_system_prompt(ctx)
        user_prompt = PromptBuilder.exercise_explanation_prompt(exercise_name, ctx)

        return await self._call_claude(system_prompt, user_prompt)

    async def analyze_progress(self, user: User, progress_data: dict) -> str:
        """Analyze training progress"""
        ctx = self._build_context(user)

        system_prompt = PromptBuilder.build_system_prompt(ctx)
        user_prompt = PromptBuilder.progress_analysis_prompt(ctx, progress_data)

        return await self._call_claude(system_prompt, user_prompt)

    async def check_safety(self, user: User, symptoms: dict) -> dict:
        """Check symptoms for safety concerns"""
        ctx = self._build_context(user)

        system_prompt = PromptBuilder.build_system_prompt(ctx)
        user_prompt = PromptBuilder.safety_alert_prompt(ctx, symptoms)

        response = await self._call_claude(system_prompt, user_prompt)

        # Parse safety assessment
        result = {
            "raw_response": response,
            "danger_level": "UNKNOWN",
            "recommendation": "PROCEED_WITH_CAUTION",
            "needs_medical": False,
        }

        # Simple parsing
        response_upper = response.upper()
        if "КРИТИЧЕСКИЙ" in response_upper:
            result["danger_level"] = "CRITICAL"
            result["recommendation"] = "STOP"
            result["needs_medical"] = True
        elif "ВЫСОКИЙ" in response_upper:
            result["danger_level"] = "HIGH"
            result["recommendation"] = "STOP"
        elif "СРЕДНИЙ" in response_upper:
            result["danger_level"] = "MEDIUM"
            result["recommendation"] = "MODIFY"
        elif "НИЗКИЙ" in response_upper:
            result["danger_level"] = "LOW"
            result["recommendation"] = "CONTINUE"

        return result

    async def chat(self, user: User, message: str,
                   conversation_history: list = None) -> str:
        """General chat with context"""
        ctx = self._build_context(user)
        system_prompt = PromptBuilder.build_system_prompt(ctx)

        # Add conversation history if provided
        if conversation_history:
            messages = conversation_history + [{"role": "user", "content": message}]
        else:
            messages = [{"role": "user", "content": message}]

        if not self.client:
            return self._offline_response(message)

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=1024,
                system=system_prompt,
                messages=messages
            )
            return response.content[0].text
        except Exception as e:
            logger.error(f"Claude API error: {e}")
            return self._offline_response(message)


# Global AI coach instance
ai_coach = AICoach()
