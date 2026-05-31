"""
Моделі активностей та їх параметрів
"""

from enum import Enum
from typing import Optional, Union
from pydantic import BaseModel, Field


class ActivityType(str, Enum):
    """Типи фізичної активності"""

    REST = "спокій"
    WALK = "ходьба"
    RUN = "біг"
    CYCLE = "велосипед"
    SWIM = "плавання"
    BOXING = "боксування"
    STAIRS = "сходи"
    STRENGTH = "силова"
    HIIT = "HIIT"
    YOGA = "йога"
    ROWING = "веслування"
    JUMP_ROPE = "скакалка"

    @property
    def met_value(self) -> float:
        """
        MET (Metabolic Equivalent of Task) - метаболічний еквівалент

        1 MET = споживання кисню в спокої (3.5 мл O2/кг/хв)
        """
        met_values = {
            ActivityType.REST: 1.0,
            ActivityType.WALK: 3.5,
            ActivityType.RUN: 8.0,
            ActivityType.CYCLE: 6.8,
            ActivityType.SWIM: 8.3,
            ActivityType.BOXING: 9.0,
            ActivityType.STAIRS: 8.5,
            ActivityType.STRENGTH: 6.0,
            ActivityType.HIIT: 10.0,
            ActivityType.YOGA: 3.0,
            ActivityType.ROWING: 7.0,
            ActivityType.JUMP_ROPE: 11.0,
        }
        return met_values[self]


# Параметри для різних активностей


class RestParameters(BaseModel):
    """Параметри стану спокою"""

    position: str = Field(
        default="сидячи", description="Положення: лежачи/сидячи/стоячи"
    )


class WalkParameters(BaseModel):
    """Параметри ходьби"""

    speed: float = Field(default=5.0, ge=2, le=15, description="Швидкість, км/год (2-15, швидка ходьба до 12)")
    incline: float = Field(default=0, ge=0, le=15, description="Нахил, %")
    surface: str = Field(
        default="асфальт", description="Тип поверхні: асфальт/бруківка/трава/пісок"
    )


class RunParameters(BaseModel):
    """Параметри бігу"""

    speed: float = Field(default=10.0, ge=2, le=25, description="Швидкість, км/год (2-25, повільний біг від 6)")
    incline: float = Field(default=0, ge=-5, le=15, description="Нахил, %")
    type: str = Field(
        default="трусцем", description="Тип: трусцем/темповий/спринт/інтервальний"
    )


class CycleParameters(BaseModel):
    """Параметри велосипеду"""

    speed: float = Field(default=20.0, ge=10, le=45, description="Швидкість, км/год")
    resistance: int = Field(default=5, ge=1, le=10, description="Опір, рівень 1-10")
    type: str = Field(default="шосе", description="Тип: шосе/гора/стаціонарний")


class SwimParameters(BaseModel):
    """Параметри плавання"""

    style: str = Field(default="кроль", description="Стиль: кроль/брас/батерфляй/спина")
    intensity: str = Field(
        default="середня", description="Інтенсивність: легка/середня/висока"
    )
    pace: str = Field(default="середній", description="Темп: повільний/середній/швидкий")


class BoxingParameters(BaseModel):
    """Параметри боксування"""

    intensity: str = Field(
        default="груша", description="Інтенсивність: груша/спаринг/змагання"
    )
    pace: int = Field(default=60, ge=20, le=100, description="Темп, ударів/хв")
    round_duration: int = Field(default=180, description="Тривалість раунду, сек")


class StairsParameters(BaseModel):
    """Параметри підйому по сходах"""

    speed: str = Field(
        default="середня", description="Швидкість: повільна/середня/швидка"
    )
    weight_carried: float = Field(
        default=0, ge=0, le=50, description="Вантаж, кг"
    )


class StrengthParameters(BaseModel):
    """Параметри силових вправ"""

    exercise_type: str = Field(
        default="пресування", description="Тип: пресування/тяги/присідання"
    )
    weight_percent: float = Field(
        default=70, ge=30, le=100, description="% від максимальної ваги"
    )
    reps: int = Field(default=10, ge=1, le=20, description="Повторень в підході")
    rest_time: int = Field(default=90, ge=30, le=300, description="Відпочинок, сек")


class HIITParameters(BaseModel):
    """Параметри високоінтенсивного інтервального тренінгу"""

    work_duration: int = Field(default=30, ge=10, le=60, description="Робота, сек")
    rest_duration: int = Field(default=30, ge=10, le=120, description="Відпочинок, сек")
    intensity: float = Field(default=90, ge=80, le=100, description="Інтенсивність, %")


class YogaParameters(BaseModel):
    """Параметри йоги"""

    style: str = Field(default="хатха", description="Стиль: хатха/віньяса/силова")
    intensity: str = Field(
        default="середня", description="Інтенсивність: легка/середня/висока"
    )


class RowingParameters(BaseModel):
    """Параметри веслування"""

    pace: int = Field(default=25, ge=15, le=40, description="Темп, гребків/хв")
    resistance: int = Field(default=5, ge=1, le=10, description="Опір, рівень 1-10")
    intensity: str = Field(
        default="середня", description="Інтенсивність: легка/середня/висока"
    )


class JumpRopeParameters(BaseModel):
    """Параметри скакалки"""

    pace: int = Field(default=120, ge=60, le=200, description="Темп, стрибків/хв")
    style: str = Field(
        default="звичайна", description="Стиль: звичайна/подвійна/перехрещення"
    )


# Union всіх параметрів
ActivityParameters = Union[
    RestParameters,
    WalkParameters,
    RunParameters,
    CycleParameters,
    SwimParameters,
    BoxingParameters,
    StairsParameters,
    StrengthParameters,
    HIITParameters,
    YogaParameters,
    RowingParameters,
    JumpRopeParameters,
]


class Activity(BaseModel):
    """
    Модель активності з параметрами

    Combines activity type with specific parameters
    """

    type: ActivityType = Field(description="Тип активності")
    parameters: Optional[ActivityParameters] = Field(
        default=None, description="Параметри активності"
    )
    duration: float = Field(default=0, ge=0, description="Тривалість, хвилини")

    def get_intensity_multiplier(self) -> float:
        """
        Розрахунок множника інтенсивності на основі параметрів

        Returns:
            float: Множник інтенсивності (0.0 - 2.0)
        """
        if self.parameters is None:
            return 0.0  # За замовчуванням - спокій!

        # СПОКІЙ - мінімальна інтенсивність для ЧСС (0), але енергія = 1 MET
        if isinstance(self.parameters, RestParameters):
            return 0.0  # Спокій = 0 для ЧСС!

        # Спеціальна логіка для кожного типу активності
        base_multiplier = 1.0

        if isinstance(self.parameters, WalkParameters):
            # Швидкість впливає на інтенсивність (ходьба: 2-8 км/год)
            speed_factor = min(1.0, max(0, (self.parameters.speed - 2) / 6))
            incline_factor = self.parameters.incline / 15
            base_multiplier = 0.3 + speed_factor * 0.4 + incline_factor * 0.2  # Max ~0.9

        elif isinstance(self.parameters, RunParameters):
            # Біг завжди інтенсивніший за ходьбу (6-25 км/год)
            speed_factor = min(1.0, max(0, (self.parameters.speed - 6) / 19))
            incline_factor = max(0, self.parameters.incline) / 15
            base_multiplier = 0.8 + speed_factor * 1.0 + incline_factor * 0.5  # Min 0.8, max ~2.3

        elif isinstance(self.parameters, CycleParameters):
            speed_factor = (self.parameters.speed - 10) / 35
            resistance_factor = self.parameters.resistance / 10
            base_multiplier = 0.5 + speed_factor * 0.5 + resistance_factor * 0.5

        elif isinstance(self.parameters, SwimParameters):
            intensity_map = {"легка": 0.5, "середня": 0.8, "висока": 1.2}
            base_multiplier = intensity_map.get(self.parameters.intensity, 0.8)

        elif isinstance(self.parameters, BoxingParameters):
            pace_factor = (self.parameters.pace - 20) / 80
            intensity_map = {"груша": 0.8, "спаринг": 1.1, "змагання": 1.5}
            base_multiplier = intensity_map.get(self.parameters.intensity, 1.0) * (
                0.7 + pace_factor * 0.3
            )

        elif isinstance(self.parameters, HIITParameters):
            intensity_factor = self.parameters.intensity / 100
            base_multiplier = 1.2 + intensity_factor * 0.8

        elif isinstance(self.parameters, StrengthParameters):
            weight_factor = self.parameters.weight_percent / 100
            base_multiplier = 0.5 + weight_factor * 0.7

        elif isinstance(self.parameters, JumpRopeParameters):
            pace_factor = (self.parameters.pace - 60) / 140
            base_multiplier = 0.8 + pace_factor * 1.2

        # Обмеження 0.1 - 2.0
        return max(0.1, min(2.0, base_multiplier))

    def get_calories_per_minute(self, user_weight: float) -> float:
        """
        Розрахунок спалення калорій за хвилину

        Args:
            user_weight: Вага користувача в кг

        Returns:
            float: Калорії за хвилину
        """
        met = self.type.met_value
        intensity = self.get_intensity_multiplier()

        # Для спокою: зберігаємо базовий MET (не множимо на 0!)
        if intensity == 0.0:  # Спокій
            effective_met = met  # 1.0 MET - базальний метаболізм
        else:
            effective_met = met * intensity

        # Формула: (MET × вага в кг × 3.5) / 200
        calories = (effective_met * user_weight * 3.5) / 200
        return round(calories, 2)

    def __str__(self) -> str:
        """Рядкове представлення активності"""
        return f"{self.type.value} (інтенсивність: {self.get_intensity_multiplier():.2f})"


# Фабричні функції для зручного створення активностей


def create_rest_activity() -> Activity:
    """Створити активність спокою"""
    return Activity(type=ActivityType.REST, parameters=RestParameters())


def create_walk_activity(speed: float = 5.0, incline: float = 0) -> Activity:
    """Створити активність ходьби"""
    return Activity(
        type=ActivityType.WALK, parameters=WalkParameters(speed=speed, incline=incline)
    )


def create_run_activity(speed: float = 10.0, incline: float = 0) -> Activity:
    """Створити активність бігу"""
    return Activity(
        type=ActivityType.RUN, parameters=RunParameters(speed=speed, incline=incline)
    )


def create_hiit_activity(
    work: int = 30, rest: int = 30, intensity: float = 90
) -> Activity:
    """Створити HIIT активність"""
    return Activity(
        type=ActivityType.HIIT,
        parameters=HIITParameters(
            work_duration=work, rest_duration=rest, intensity=intensity
        ),
    )


if __name__ == "__main__":
    # Приклади використання
    print("=== Приклади активностей ===\n")

    # Спокій
    rest = create_rest_activity()
    print(f"1. {rest}")
    print(f"   MET: {rest.type.met_value}")
    print(f"   Інтенсивність: {rest.get_intensity_multiplier():.2f}")
    print(f"   Калорії/хв (70кг): {rest.get_calories_per_minute(70):.2f}\n")

    # Ходьба
    walk = create_walk_activity(speed=6, incline=5)
    print(f"2. {walk}")
    print(f"   Калорії/хв (70кг): {walk.get_calories_per_minute(70):.2f}\n")

    # Біг
    run = create_run_activity(speed=12, incline=2)
    print(f"3. {run}")
    print(f"   Калорії/хв (70кг): {run.get_calories_per_minute(70):.2f}\n")

    # HIIT
    hiit = create_hiit_activity(work=30, rest=15, intensity=95)
    print(f"4. {hiit}")
    print(f"   Калорії/хв (70кг): {hiit.get_calories_per_minute(70):.2f}\n")
