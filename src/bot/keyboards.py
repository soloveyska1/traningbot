"""
Keyboard builders for beautiful UI
"""
from aiogram.types import (
    InlineKeyboardMarkup, InlineKeyboardButton,
    ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
)
from aiogram.utils.keyboard import InlineKeyboardBuilder, ReplyKeyboardBuilder

from src.config import Emoji


class MainMenuKeyboard:
    """Main menu keyboard"""

    @staticmethod
    def get() -> InlineKeyboardMarkup:
        builder = InlineKeyboardBuilder()

        builder.row(
            InlineKeyboardButton(
                text=f"{Emoji.MUSCLE} Тренировка",
                callback_data="menu:workout"
            ),
            InlineKeyboardButton(
                text=f"{Emoji.CHART} Прогресс",
                callback_data="menu:progress"
            )
        )
        builder.row(
            InlineKeyboardButton(
                text=f"{Emoji.SUN} Чек-ин",
                callback_data="menu:checkin"
            ),
            InlineKeyboardButton(
                text=f"{Emoji.BRAIN} Тренер",
                callback_data="menu:coach"
            )
        )
        builder.row(
            InlineKeyboardButton(
                text=f"{Emoji.FOOD} Питание",
                callback_data="menu:nutrition"
            ),
            InlineKeyboardButton(
                text=f"{Emoji.SLEEP} Восстановление",
                callback_data="menu:recovery"
            )
        )
        builder.row(
            InlineKeyboardButton(
                text=f"{Emoji.GEAR} Настройки",
                callback_data="menu:settings"
            ),
            InlineKeyboardButton(
                text=f"{Emoji.TROPHY} Достижения",
                callback_data="menu:achievements"
            )
        )

        return builder.as_markup()


class OnboardingKeyboards:
    """Keyboards for onboarding flow"""

    @staticmethod
    def start_onboarding() -> InlineKeyboardMarkup:
        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(
                text=f"{Emoji.ROCKET} Начать настройку",
                callback_data="onboarding:start"
            )
        )
        return builder.as_markup()

    @staticmethod
    def gender() -> InlineKeyboardMarkup:
        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(text="Мужской", callback_data="gender:male"),
            InlineKeyboardButton(text="Женский", callback_data="gender:female")
        )
        builder.row(
            InlineKeyboardButton(text="Другой", callback_data="gender:other")
        )
        return builder.as_markup()

    @staticmethod
    def yes_no(prefix: str) -> InlineKeyboardMarkup:
        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(text=f"{Emoji.CHECK} Да", callback_data=f"{prefix}:yes"),
            InlineKeyboardButton(text=f"{Emoji.CROSS} Нет", callback_data=f"{prefix}:no")
        )
        return builder.as_markup()

    @staticmethod
    def severity() -> InlineKeyboardMarkup:
        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(text="Лёгкая", callback_data="severity:mild"),
            InlineKeyboardButton(text="Средняя", callback_data="severity:moderate"),
            InlineKeyboardButton(text="Тяжёлая", callback_data="severity:severe")
        )
        return builder.as_markup()

    @staticmethod
    def experience_level() -> InlineKeyboardMarkup:
        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(text="Новичок", callback_data="exp:beginner"),
            InlineKeyboardButton(text="Средний", callback_data="exp:intermediate")
        )
        builder.row(
            InlineKeyboardButton(text="Продвинутый", callback_data="exp:advanced"),
            InlineKeyboardButton(text="Возвращаюсь", callback_data="exp:returning")
        )
        return builder.as_markup()

    @staticmethod
    def training_goal() -> InlineKeyboardMarkup:
        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(text=f"{Emoji.WEIGHT} Сила", callback_data="goal:strength"),
            InlineKeyboardButton(text=f"{Emoji.MUSCLE} Масса", callback_data="goal:hypertrophy")
        )
        builder.row(
            InlineKeyboardButton(text=f"{Emoji.HEART} Здоровье", callback_data="goal:health"),
            InlineKeyboardButton(text=f"{Emoji.RUNNING} Выносливость", callback_data="goal:endurance")
        )
        return builder.as_markup()

    @staticmethod
    def focus_exercises() -> InlineKeyboardMarkup:
        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(text="Жим лёжа", callback_data="focus:bench_press"),
            InlineKeyboardButton(text="Присед", callback_data="focus:squat")
        )
        builder.row(
            InlineKeyboardButton(text="Становая", callback_data="focus:deadlift"),
            InlineKeyboardButton(text="Все базовые", callback_data="focus:all_compounds")
        )
        builder.row(
            InlineKeyboardButton(text="Без особого фокуса", callback_data="focus:none")
        )
        return builder.as_markup()

    @staticmethod
    def days_per_week() -> InlineKeyboardMarkup:
        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(text="2 дня", callback_data="days:2"),
            InlineKeyboardButton(text="3 дня", callback_data="days:3"),
            InlineKeyboardButton(text="4 дня", callback_data="days:4")
        )
        builder.row(
            InlineKeyboardButton(text="5 дней", callback_data="days:5"),
            InlineKeyboardButton(text="6 дней", callback_data="days:6")
        )
        return builder.as_markup()

    @staticmethod
    def session_duration() -> InlineKeyboardMarkup:
        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(text="30 мин", callback_data="duration:30"),
            InlineKeyboardButton(text="45 мин", callback_data="duration:45"),
            InlineKeyboardButton(text="60 мин", callback_data="duration:60")
        )
        builder.row(
            InlineKeyboardButton(text="75 мин", callback_data="duration:75"),
            InlineKeyboardButton(text="90 мин", callback_data="duration:90")
        )
        return builder.as_markup()

    @staticmethod
    def equipment() -> InlineKeyboardMarkup:
        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(text=f"{Emoji.CHECK} Полный зал", callback_data="equip:full_gym")
        )
        builder.row(
            InlineKeyboardButton(text="Только гантели", callback_data="equip:dumbbells"),
            InlineKeyboardButton(text="Дома (минимум)", callback_data="equip:home")
        )
        return builder.as_markup()

    @staticmethod
    def confirm() -> InlineKeyboardMarkup:
        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(text=f"{Emoji.CHECK} Подтвердить", callback_data="onboarding:confirm"),
            InlineKeyboardButton(text=f"{Emoji.PENCIL} Изменить", callback_data="onboarding:edit")
        )
        return builder.as_markup()


class CheckInKeyboards:
    """Keyboards for daily check-in"""

    @staticmethod
    def scale_1_10(prefix: str) -> InlineKeyboardMarkup:
        builder = InlineKeyboardBuilder()
        # Row 1: 1-5
        for i in range(1, 6):
            builder.add(InlineKeyboardButton(text=str(i), callback_data=f"{prefix}:{i}"))
        builder.adjust(5)
        # Row 2: 6-10
        builder2 = InlineKeyboardBuilder()
        for i in range(6, 11):
            builder2.add(InlineKeyboardButton(text=str(i), callback_data=f"{prefix}:{i}"))
        builder2.adjust(5)

        # Combine
        builder.attach(builder2)
        return builder.as_markup()

    @staticmethod
    def sleep_hours() -> InlineKeyboardMarkup:
        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(text="< 5ч", callback_data="sleep_h:4"),
            InlineKeyboardButton(text="5-6ч", callback_data="sleep_h:5.5"),
            InlineKeyboardButton(text="6-7ч", callback_data="sleep_h:6.5")
        )
        builder.row(
            InlineKeyboardButton(text="7-8ч", callback_data="sleep_h:7.5"),
            InlineKeyboardButton(text="8-9ч", callback_data="sleep_h:8.5"),
            InlineKeyboardButton(text="9+ч", callback_data="sleep_h:9")
        )
        return builder.as_markup()

    @staticmethod
    def body_feeling() -> InlineKeyboardMarkup:
        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(text="Зажат 😤", callback_data="body:stiff"),
            InlineKeyboardButton(text="Свежий 😊", callback_data="body:fresh")
        )
        builder.row(
            InlineKeyboardButton(text="Болит 😣", callback_data="body:sore"),
            InlineKeyboardButton(text="Энергичный ⚡", callback_data="body:energized")
        )
        return builder.as_markup()

    @staticmethod
    def mood() -> InlineKeyboardMarkup:
        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(text="Воодушевлён 🔥", callback_data="mood:excited"),
            InlineKeyboardButton(text="Спокоен 😌", callback_data="mood:calm")
        )
        builder.row(
            InlineKeyboardButton(text="Тревожен 😰", callback_data="mood:anxious"),
            InlineKeyboardButton(text="Устал 😴", callback_data="mood:tired")
        )
        builder.row(
            InlineKeyboardButton(text="Нормально 😐", callback_data="mood:neutral")
        )
        return builder.as_markup()


class WorkoutKeyboards:
    """Keyboards for workout flow"""

    @staticmethod
    def workout_actions() -> InlineKeyboardMarkup:
        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(
                text=f"{Emoji.ROCKET} Начать тренировку",
                callback_data="workout:start"
            )
        )
        builder.row(
            InlineKeyboardButton(
                text=f"{Emoji.PENCIL} Изменить",
                callback_data="workout:modify"
            ),
            InlineKeyboardButton(
                text=f"{Emoji.CALENDAR} Перенести",
                callback_data="workout:reschedule"
            )
        )
        return builder.as_markup()

    @staticmethod
    def exercise_actions() -> InlineKeyboardMarkup:
        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(
                text=f"{Emoji.CHECK} Готово",
                callback_data="exercise:done"
            ),
            InlineKeyboardButton(
                text=f"{Emoji.ARROW_RIGHT} Пропустить",
                callback_data="exercise:skip"
            )
        )
        builder.row(
            InlineKeyboardButton(
                text=f"{Emoji.BOOK} Как выполнять?",
                callback_data="exercise:explain"
            )
        )
        builder.row(
            InlineKeyboardButton(
                text=f"{Emoji.WARNING} Проблема/боль",
                callback_data="exercise:problem"
            )
        )
        return builder.as_markup()

    @staticmethod
    def rpe_scale() -> InlineKeyboardMarkup:
        builder = InlineKeyboardBuilder()
        # RPE descriptions
        builder.row(
            InlineKeyboardButton(text="5 (легко)", callback_data="rpe:5"),
            InlineKeyboardButton(text="6", callback_data="rpe:6")
        )
        builder.row(
            InlineKeyboardButton(text="7 (нормально)", callback_data="rpe:7"),
            InlineKeyboardButton(text="7.5", callback_data="rpe:7.5")
        )
        builder.row(
            InlineKeyboardButton(text="8 (тяжело)", callback_data="rpe:8"),
            InlineKeyboardButton(text="8.5", callback_data="rpe:8.5")
        )
        builder.row(
            InlineKeyboardButton(text="9 (очень тяжело)", callback_data="rpe:9")
        )
        return builder.as_markup()

    @staticmethod
    def workout_feedback() -> InlineKeyboardMarkup:
        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(text="Слишком легко", callback_data="feedback:too_easy"),
            InlineKeyboardButton(text="В самый раз", callback_data="feedback:just_right")
        )
        builder.row(
            InlineKeyboardButton(text="Тяжеловато", callback_data="feedback:challenging"),
            InlineKeyboardButton(text="Слишком тяжело", callback_data="feedback:too_hard")
        )
        return builder.as_markup()

    @staticmethod
    def continue_or_finish() -> InlineKeyboardMarkup:
        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(
                text=f"{Emoji.ARROW_RIGHT} Следующее упражнение",
                callback_data="workout:next_exercise"
            )
        )
        builder.row(
            InlineKeyboardButton(
                text=f"{Emoji.CHECK} Завершить тренировку",
                callback_data="workout:finish"
            )
        )
        return builder.as_markup()


class ProgressKeyboards:
    """Keyboards for progress section"""

    @staticmethod
    def progress_menu() -> InlineKeyboardMarkup:
        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(text=f"{Emoji.CHART} Графики", callback_data="progress:charts"),
            InlineKeyboardButton(text=f"{Emoji.TROPHY} Рекорды", callback_data="progress:prs")
        )
        builder.row(
            InlineKeyboardButton(text=f"{Emoji.CALENDAR} История", callback_data="progress:history"),
            InlineKeyboardButton(text=f"{Emoji.MUSCLE} Измерения", callback_data="progress:measurements")
        )
        builder.row(
            InlineKeyboardButton(text=f"{Emoji.ARROW_LEFT} Назад", callback_data="menu:back")
        )
        return builder.as_markup()


class SettingsKeyboards:
    """Keyboards for settings"""

    @staticmethod
    def settings_menu() -> InlineKeyboardMarkup:
        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(text=f"{Emoji.PENCIL} Профиль", callback_data="settings:profile"),
            InlineKeyboardButton(text=f"{Emoji.HEARTBEAT} Здоровье", callback_data="settings:medical")
        )
        builder.row(
            InlineKeyboardButton(text=f"{Emoji.BELL} Уведомления", callback_data="settings:notifications"),
            InlineKeyboardButton(text=f"{Emoji.CLOCK} Расписание", callback_data="settings:schedule")
        )
        builder.row(
            InlineKeyboardButton(text=f"{Emoji.ARROW_LEFT} Назад", callback_data="menu:back")
        )
        return builder.as_markup()


class CommonKeyboards:
    """Common keyboards used across the bot"""

    @staticmethod
    def back_to_menu() -> InlineKeyboardMarkup:
        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(text=f"{Emoji.ARROW_LEFT} В меню", callback_data="menu:back")
        )
        return builder.as_markup()

    @staticmethod
    def cancel() -> InlineKeyboardMarkup:
        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(text=f"{Emoji.CROSS} Отмена", callback_data="action:cancel")
        )
        return builder.as_markup()

    @staticmethod
    def confirm_cancel() -> InlineKeyboardMarkup:
        builder = InlineKeyboardBuilder()
        builder.row(
            InlineKeyboardButton(text=f"{Emoji.CHECK} Подтвердить", callback_data="action:confirm"),
            InlineKeyboardButton(text=f"{Emoji.CROSS} Отмена", callback_data="action:cancel")
        )
        return builder.as_markup()

    @staticmethod
    def remove_keyboard() -> ReplyKeyboardRemove:
        return ReplyKeyboardRemove()
