"""Input validation. Returns friendly messages and never raises."""

from datetime import datetime

WATER_LEVELS = ["ankle", "knee", "waist", "chest", "above_head"]
DATE_FORMAT = "%Y-%m-%d %H:%M"
MIN_USERNAME_LENGTH = 3
MIN_PASSWORD_LENGTH = 8
MIN_DESCRIPTION_LENGTH = 10


def _check_coordinate(value, low, high, label):
    """Return an error message for a bad coordinate, or None if it is fine."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        return f"{label} must be a number."
    if not low <= number <= high:
        return f"{label} must be between {low} and {high}."
    return None


def validate_report(
    location_name, latitude, longitude, water_level, description, observed_at
) -> dict:
    """Return {field: message}. An empty dict means the report is valid."""
    errors = {}
    if not location_name or not location_name.strip():
        errors["location_name"] = "Please enter the location."

    lat_error = _check_coordinate(latitude, -90, 90, "Latitude")
    if lat_error:
        errors["latitude"] = lat_error
    lon_error = _check_coordinate(longitude, -180, 180, "Longitude")
    if lon_error:
        errors["longitude"] = lon_error

    if water_level not in WATER_LEVELS:
        errors["water_level"] = "Please choose a water level."

    if not description or len(description.strip()) < MIN_DESCRIPTION_LENGTH:
        errors["description"] = (
            f"Describe what you saw (at least {MIN_DESCRIPTION_LENGTH} characters)."
        )

    try:
        datetime.strptime(observed_at, DATE_FORMAT)
    except (TypeError, ValueError):
        errors["observed_at"] = "Use the format YYYY-MM-DD HH:MM."
    return errors


def validate_registration(username, password, username_taken: bool) -> dict:
    """Return {field: message}. The caller tells us if the username is taken."""
    errors = {}
    if not username or len(username.strip()) < MIN_USERNAME_LENGTH:
        errors["username"] = (
            f"Username must be at least {MIN_USERNAME_LENGTH} characters."
        )
    elif username_taken:
        errors["username"] = "That username is already taken."
    if not password or len(password) < MIN_PASSWORD_LENGTH:
        errors["password"] = (
            f"Password must be at least {MIN_PASSWORD_LENGTH} characters."
        )
    return errors