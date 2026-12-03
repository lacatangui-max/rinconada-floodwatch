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
        observed = datetime.strptime(observed_at, DATE_FORMAT)
        if observed > datetime.now():
            errors["observed_at"] = "The observation time cannot be in the future."
    except (TypeError, ValueError):
        errors["observed_at"] = "Use the format YYYY-MM-DD HH:MM."

    if municipality is not None and municipality not in MUNICIPALITIES:
        errors["municipality"] = "Please choose a municipality."
    if barangay is not None and not barangay.strip():
        errors["barangay"] = "Please choose a barangay."
    return errors


def validate_registration(username, password, username_taken: bool) -> dict:
    """Return {field: message}. The caller tells us if the username is taken."""
    errors = {}
    if not username or len(username.strip()) < MIN_USERNAME_LENGTH:
        errors["username"] = (
            f"Username must be at least {MIN_USERNAME_LENGTH} characters."
        )
    elif username_taken:
        errors["username"] = "That email or phone number is already registered."
    if not password or len(password) < MIN_PASSWORD_LENGTH:
        errors["password"] = (
            f"Password must be at least {MIN_PASSWORD_LENGTH} characters."
        )
    return errors


def validate_contact(contact) -> dict:
    """Check that the contact is an email or a Philippine mobile number."""
    value = (contact or "").strip().replace(" ", "").replace("-", "")
    if EMAIL_PATTERN.match(value) or PHONE_PATTERN.match(value):
        return {}
    return {"username": "Enter a valid email or phone number (09XXXXXXXXX)."}


def validate_profile(full_name, municipality, barangay) -> dict:
    """Check the extra fields collected when a resident registers."""
    errors = {}
    if not full_name or not full_name.strip():
        errors["full_name"] = "Please enter your full name."
    if municipality not in MUNICIPALITIES:
        errors["municipality"] = "Please choose a municipality."
    if not barangay or not barangay.strip():
        errors["barangay"] = "Please choose a barangay."
    return errors