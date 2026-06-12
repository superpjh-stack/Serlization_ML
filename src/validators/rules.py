"""Domain-level validation constants and helpers for sterilization ML."""

F_VALUE_THRESHOLD = 6.0
SCORE_MIN = 1
SCORE_MAX = 5
TEMPERATURE_MIN = 0.0
TEMPERATURE_MAX = 150.0
RECIPE_TEMP_MIN = 100.0
RECIPE_TEMP_MAX = 140.0


def validate_f_pass(f_value: float) -> bool:
    """Return expected f_value_pass given an F₀ value."""
    return f_value >= F_VALUE_THRESHOLD


def validate_temperature(value: float) -> bool:
    """Return True if sensor temperature is within allowed range."""
    return TEMPERATURE_MIN <= value <= TEMPERATURE_MAX


def validate_score(value: int) -> bool:
    """Return True if quality score is within 1-5."""
    return SCORE_MIN <= value <= SCORE_MAX
