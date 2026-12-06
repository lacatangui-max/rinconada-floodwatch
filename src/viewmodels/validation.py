
"""Input validation. Returns friendly messages and never raises."""

import re
from datetime import datetime

from constants import MUNICIPALITIES, WATER_LEVEL_LABELS

WATER_LEVELS = list(WATER_LEVEL_LABELS)
DATE_FORMAT = "%Y-%m-%d %H:%M"
MIN_USERNAME_LENGTH = 3
MIN_PASSWORD_LENGTH = 8
MIN_DESCRIPTION_LENGTH = 10

EMAIL_PATTERN = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
PHONE_PATTERN = re.compile(r"^(09|\+639)\d{9}$")


def _check_coordinate(value, field, minimum, maximum, errors):
    """Validate a coordinate and add a friendly error when invalid."""
    try:
        number = float(value)
    except (TypeError, ValueError):
        errors[field] = f"Please enter a valid {field}."
        return

    if not minimum <= number <= maximum:
        errors[field] = (
            f"{field.capitalize()} must be between {minimum} and {maximum}."
        )


def validate_report(
    location_name,
    latitude,
    longitude,
    water_level,
    description,
    observed_at,
    municipality=None,
    barangay=None,
) -> dict:
    """Return {field: message}. An empty dict means the report is valid."""
    errors = {}

    # Location name
    if not isinstance(location_name, str) or not location_name.strip():
        errors["location_name"] = "Please enter the location."

    # Coordinates are optional, but must be supplied as a pair.
    latitude_missing = latitude in (None, "")
    longitude_missing = longitude in (None, "")

    if latitude_missing != longitude_missing:
        errors["latitude"] = "Both coordinates must be provided together."
        errors["longitude"] = "Both coordinates must be provided together."

    elif not latitude_missing:
        _check_coordinate(latitude, "latitude", -90, 90, errors)
        _check_coordinate(longitude, "longitude", -180, 180, errors)

    # Water level
    if water_level not in WATER_LEVELS:
        errors["water_level"] = "Please choose a water level."

    # Description
    if (
        not isinstance(description, str)
        or len(description.strip()) < MIN_DESCRIPTION_LENGTH
    ):
        errors["description"] = (
            f"Describe what you saw (at least {MIN_DESCRIPTION_LENGTH} characters)."
        )

    # Observation date and time
    try:
        observed = datetime.strptime(observed_at, DATE_FORMAT)
        if observed > datetime.now():
            errors["observed_at"] = "The observation time cannot be in the future."
    except (TypeError, ValueError):
        errors["observed_at"] = "Use the format YYYY-MM-DD HH:MM."

    # Municipality and barangay
    if municipality is not None and municipality not in MUNICIPALITIES:
        errors["municipality"] = "Please choose a municipality."

    if barangay is not None:
        if not isinstance(barangay, str) or not barangay.strip():
            errors["barangay"] = "Please choose a barangay."

    return errors


def validate_registration(username, password, username_taken: bool) -> dict:
    """Return validation errors for a new account."""
    errors = {}

    if not isinstance(username, str) or len(username.strip()) < MIN_USERNAME_LENGTH:
        errors["username"] = (
            f"Username must be at least {MIN_USERNAME_LENGTH} characters."
        )
    elif username_taken:
        errors["username"] = "That email or phone number is already registered."

    if not isinstance(password, str) or len(password) < MIN_PASSWORD_LENGTH:
        errors["password"] = (
            f"Password must be at least {MIN_PASSWORD_LENGTH} characters."
        )

    return errors


def validate_contact(contact) -> dict:
    """Check that the contact is an email or a Philippine mobile number."""
    value = (contact or "").strip().replace(" ", "").replace("-", "")

    if EMAIL_PATTERN.fullmatch(value) or PHONE_PATTERN.fullmatch(value):
        return {}

    return {
        "username": "Enter a valid email or phone number (09XXXXXXXXX)."
    }


def validate_profile(full_name, municipality, barangay) -> dict:
    """Check the extra fields collected when a resident registers."""
    errors = {}

    if not isinstance(full_name, str) or not full_name.strip():
        errors["full_name"] = "Please enter your full name."

    if municipality not in MUNICIPALITIES:
        errors["municipality"] = "Please choose a municipality."

    if not isinstance(barangay, str) or not barangay.strip():
        errors["barangay"] = "Please choose a barangay."

    return errors
