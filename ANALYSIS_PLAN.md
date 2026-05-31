"""
Українська локалізація для HeartBeat
"""

TRANSLATIONS = {
    # Загальні
    "app_title": "HeartBeat - Симулятор Серцебиття та Дихання",
    "start": "Старт",
    "stop": "Стоп",
    "reset": "Скинути",

    # Параметри користувача
    "user_parameters": "Параметри Користувача",
    "height": "Зріст (см)",
    "weight": "Вага (кг)",
    "age": "Вік (років)",
    "sex": "Стать",
    "male": "Чоловіча",
    "female": "Жіноча",

    # Рівень тренованості
    "fitness_level": "Рівень тренованості",
    "beginner": "Новачок",
    "amateur": "Любитель",
    "intermediate": "Середній",
    "athlete": "Спортсмен",
    "professional": "Професіонал",

    # Медичні стани
    "medical_conditions": "Медичні стани",
    "cardiovascular_disease": "Серцево-судинні захворювання",
    "hypertension": "Гіпертонія",
    "arrhythmia": "Аритмія",
    "asthma": "Астма/Бронхіт",

    # Додаткові параметри
    "additional_params": "Додаткові параметри",
    "fatigue_level": "Рівень втоми (%)",
    "stress_level": "Рівень стресу (%)",
    "hydration": "Гідратація (%)",

    # Активності
    "activities": "Активності",
    "rest": "Спокій",
    "walk": "Ходьба",
    "run": "Біг",
    "cycle": "Велосипед",
    "swim": "Плавання",
    "boxing": "Боксування",
    "stairs": "Сходи",
    "strength": "Силова",
    "hiit": "HIIT",
    "yoga": "Йога",
    "rowing": "Веслування",
    "jump_rope": "Скакалка",

    # Параметри активностей
    "activity_params": "Параметри активності",
    "speed": "Швидкість (км/год)",
    "incline": "Нахил (%)",
    "resistance": "Опір",
    "intensity": "Інтенсивність",

    # Метрики
    "metrics": "Метрики",
    "heart_rate": "ЧСС",
    "breathing_rate": "Дихання",
    "bpm": "уд/хв",
    "breaths_per_min": "вд/хв",
    "vo2": "VO₂",
    "hrv": "HRV",
    "temperature": "Температура",
    "calories": "Калорії",
    "tidal_volume": "Об'єм вдиху",

    # Зони пульсу
    "heart_zones": "Зони пульсу",
    "zone_rest": "Спокій",
    "zone_fat_burn": "Жиросжигання",
    "zone_aerobic": "Аеробна",
    "zone_anaerobic": "Анаеробна",
    "zone_maximum": "Максимальна",

    # Результати
    "bmi": "ІМТ",
    "bmi_underweight": "Недостатня вага",
    "bmi_normal": "Норма",
    "bmi_overweight": "Надмірна вага",
    "bmi_obese": "Ожиріння",

    # Повідомлення
    "simulation_running": "Симуляція активна",
    "simulation_stopped": "Симуляція зупинена",
    "fill_all_params": "Заповніть усі параметри",
}


def t(key: str) -> str:
    """
    Отримати переклад за ключем

    Args:
        key: Ключ перекладу

    Returns:
        str: Переклад або сам ключ, якщо переклад не знайдено
    """
    return TRANSLATIONS.get(key, key)


# Короткий alias
_ = t
