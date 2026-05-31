"""
Модель профілю користувача з валідацією
"""

from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, field_validator, computed_field
from loguru import logger


class Sex(str, Enum):
    """Стать користувача"""

    MALE = "чоловіча"
    FEMALE = "жіноча"


class FitnessLevel(str, Enum):
    """Рівень фізичної підготовки"""

    BEGINNER = "новачок"
    AMATEUR = "любитель"
    INTERMEDIATE = "середній"
    ATHLETE = "спортсмен"
    PROFESSIONAL = "професіонал"

    @property
    def coefficient(self) -> float:
        """Коефіцієнт для розрахунку ЧСС"""
        coefficients = {
            FitnessLevel.BEGINNER: 1.15,
            FitnessLevel.AMATEUR: 1.08,
            FitnessLevel.INTERMEDIATE: 1.0,
            FitnessLevel.ATHLETE: 0.92,
            FitnessLevel.PROFESSIONAL: 0.85,
        }
        return coefficients[self]


class MedicalConditions(BaseModel):
    """Медичні стани та генетичні фактори"""

    cardiovascular_disease: bool = Field(
        default=False, description="Схильність до серцево-судинних захворювань"
    )
    hypertension: bool = Field(default=False, description="Гіпертонія")
    arrhythmia: bool = Field(default=False, description="Аритмія")
    asthma: bool = Field(default=False, description="Астма/Бронхіт")


class UserProfile(BaseModel):
    """
    Профіль користувача з повною валідацією

    Attributes:
        height: Зріст в сантиметрах (140-220)
        weight: Вага в кілограмах (40-200)
        age: Вік в роках (10-100)
        sex: Стать (чоловіча/жіноча)
        fitness_level: Рівень тренованості
        medical_conditions: Медичні стани
        fatigue_level: Рівень втоми (0-100%)
        stress_level: Рівень стресу (0-100%)
        last_meal_hours: Годин після останнього прийому їжі (0-4)
        hydration: Рівень гідратації (0-100%)
    """

    height: int = Field(ge=140, le=220, description="Зріст в см")
    weight: float = Field(ge=40, le=200, description="Вага в кг")
    age: int = Field(ge=10, le=100, description="Вік в роках")
    sex: Sex = Field(description="Стать")
    fitness_level: FitnessLevel = Field(
        default=FitnessLevel.INTERMEDIATE, description="Рівень тренованості"
    )
    medical_conditions: MedicalConditions = Field(
        default_factory=MedicalConditions, description="Медичні стани"
    )
    fatigue_level: float = Field(default=0.0, ge=0, le=100, description="Рівень втоми %")
    stress_level: float = Field(default=0.0, ge=0, le=100, description="Рівень стресу %")
    last_meal_hours: float = Field(default=2.0, ge=0, le=4, description="Годин після їжі")
    hydration: float = Field(default=70.0, ge=0, le=100, description="Гідратація %")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "height": 175,
                    "weight": 70,
                    "age": 30,
                    "sex": "чоловіча",
                    "fitness_level": "середній",
                    "medical_conditions": {
                        "cardiovascular_disease": False,
                        "hypertension": False,
                        "arrhythmia": False,
                        "asthma": False,
                    },
                    "fatigue_level": 20,
                    "stress_level": 30,
                    "last_meal_hours": 2,
                    "hydration": 75,
                }
            ]
        }
    }

    @field_validator("age")
    @classmethod
    def validate_age(cls, v: int) -> int:
        """Валідація віку з попередженням для дітей"""
        if v < 18:
            logger.warning("Симулятор оптимізовано для дорослих (18+)")
        return v

    @field_validator("weight", "height")
    @classmethod
    def validate_measurements(cls, v: float, info) -> float:
        """Валідація фізичних параметрів"""
        field_name = info.field_name
        if field_name == "weight" and v < 50:
            logger.warning(f"Низька вага: {v} кг - результати можуть бути неточними")
        elif field_name == "height" and v < 150:
            logger.warning(f"Низький зріст: {v} см - результати можуть бути неточними")
        return v

    @computed_field
    @property
    def bmi(self) -> float:
        """
        Розрахунок індексу маси тіла (ІМТ)

        Returns:
            float: ІМТ = вага(кг) / (зріст(м))²
        """
        height_m = self.height / 100
        return round(self.weight / (height_m**2), 1)

    @computed_field
    @property
    def bmi_category(self) -> str:
        """
        Категорія ІМТ згідно класифікації ВООЗ

        Returns:
            str: Категорія (недостатня вага, норма, надмірна вага, ожиріння)
        """
        bmi = self.bmi
        if bmi < 18.5:
            return "недостатня вага"
        elif 18.5 <= bmi < 25:
            return "норма"
        elif 25 <= bmi < 30:
            return "надмірна вага"
        else:
            return "ожиріння"

    @computed_field
    @property
    def max_heart_rate(self) -> int:
        """
        Максимальна ЧСС за формулою: 220 - вік

        Returns:
            int: Максимальна ЧСС в ударах на хвилину
        """
        return 220 - self.age

    @computed_field
    @property
    def resting_heart_rate(self) -> int:
        """
        Базова ЧСС спокою з урахуванням всіх факторів

        На основі досліджень:
        - BMI 22.9: RHR 75.5 bpm (норма)
        - BMI 32.5: RHR 78-85 bpm (ожиріння)
        - Overweight: +17.8% від норми (84.6 bpm)

        Returns:
            int: ЧСС спокою в ударах на хвилину (50-110 уд/хв)
        """
        # Базова ЧСС спокою: 65-70 уд/хв для здорової людини середнього віку
        base_rhr = 68

        # Корекція на вік (РЕАЛЬНІ ДАНІ)
        if self.age > 60:
            base_rhr += 8  # Старші мають вищу ЧСС
        elif self.age > 40:
            base_rhr += 5  # 40-60 років
        elif self.age < 25:
            base_rhr -= 3  # Молоді мають нижчу ЧСС

        # Корекція на стать (жінки +3-5 уд/хв за дослідженнями)
        if self.sex == Sex.FEMALE:
            base_rhr += 4

        # Корекція на рівень тренованості (ГОЛОВНИЙ ФАКТОР!)
        fitness_adjustment = {
            FitnessLevel.BEGINNER: 10,      # Нетреновані
            FitnessLevel.AMATEUR: 5,        # Любителі
            FitnessLevel.INTERMEDIATE: 0,   # Середній рівень
            FitnessLevel.ATHLETE: -10,      # Спортсмени
            FitnessLevel.PROFESSIONAL: -15, # Професіонали (40-50 bpm)
        }
        base_rhr += fitness_adjustment[self.fitness_level]

        # Корекція на ІМТ (КРИТИЧНИЙ ФАКТОР! За дослідженнями!)
        # Research: overweight RHR +17.8% від норми
        if self.bmi >= 40:
            base_rhr += 25  # Morbid obesity - критичний вплив на ЧСС
        elif self.bmi >= 35:
            base_rhr += 20  # Severe obesity класу III
        elif self.bmi >= 30:
            base_rhr += 15  # Obesity класу I-II (78-85 bpm за дослідженнями)
        elif self.bmi >= 27:
            base_rhr += 10  # Overweight (84.6 bpm за дослідженнями)
        elif self.bmi >= 25:
            base_rhr += 5   # Легка надмірна вага

        # Корекція на медичні стани
        if self.medical_conditions.hypertension:
            base_rhr += 6  # Гіпертонія - тахікардія
        if self.medical_conditions.cardiovascular_disease:
            base_rhr += 5  # ССЗ - підвищена ЧСС
        if self.medical_conditions.arrhythmia:
            base_rhr += 3  # Аритмія

        # Корекція на стрес (СИЛЬНО!)
        # Стрес значно підвищує пульс навіть у спокої
        base_rhr += int(self.stress_level * 0.25)  # До +25 при максимальному стресі!

        # Корекція на втому (ВАЖЛИВО!)
        base_rhr += int(self.fatigue_level * 0.12)  # До +12 при максимальній втомі

        # Обмеження: РЕАЛІСТИЧНІ МЕЖІ для спокою
        # Норма: 60-100, але для ожиріння може бути 85-100+
        return max(45, min(110, base_rhr))

    def get_heart_rate_zones(self) -> dict[str, tuple[int, int]]:
        """
        Розрахунок зон пульсу за методом Карвонена

        Returns:
            dict: Словник з назвами зон та діапазонами (мін, макс)
        """
        max_hr = self.max_heart_rate
        rest_hr = self.resting_heart_rate
        reserve = max_hr - rest_hr

        zones = {
            "спокій": (rest_hr, int(rest_hr + reserve * 0.5)),
            "жиросжигання": (
                int(rest_hr + reserve * 0.5),
                int(rest_hr + reserve * 0.7),
            ),
            "аеробна": (int(rest_hr + reserve * 0.7), int(rest_hr + reserve * 0.8)),
            "анаеробна": (int(rest_hr + reserve * 0.8), int(rest_hr + reserve * 0.9)),
            "максимальна": (int(rest_hr + reserve * 0.9), max_hr),
        }

        return zones

    def __str__(self) -> str:
        """Рядкове представлення профілю"""
        return (
            f"Профіль: {self.age}р, {self.sex.value}, "
            f"{self.height}см, {self.weight}кг (ІМТ: {self.bmi})"
        )


if __name__ == "__main__":
    # Приклад використання
    user = UserProfile(
        height=175,
        weight=70,
        age=30,
        sex=Sex.MALE,
        fitness_level=FitnessLevel.INTERMEDIATE,
        stress_level=25,
    )

    print(user)
    print(f"ІМТ: {user.bmi} ({user.bmi_category})")
    print(f"ЧСС спокою: {user.resting_heart_rate} уд/хв")
    print(f"Максимальна ЧСС: {user.max_heart_rate} уд/хв")
    print("\nЗони пульсу:")
    for zone, (min_hr, max_hr) in user.get_heart_rate_zones().items():
        print(f"  {zone}: {min_hr}-{max_hr} уд/хв")
