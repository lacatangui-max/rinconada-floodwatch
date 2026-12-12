
from viewmodels.validation import (
    validate_profile,
    validate_registration,
    validate_report,
)

VALID = {
    "location_name": "Nabua Poblacion",
    "latitude": "13.41",
    "longitude": "123.37",
    "water_level": "knee",
    "description": "Road is flooded near the market",
    "observed_at": "2026-12-01 10:00",
}


def check(**overrides):
    data = dict(VALID)
    data.update(overrides)
    return validate_report(**data)


def test_valid_report_has_no_errors():
    assert check() == {}


def test_empty_location_is_rejected():
    assert "location_name" in check(location_name="   ")


def test_latitude_must_be_a_number():
    assert "latitude" in check(latitude="abc")


def test_longitude_out_of_range():
    assert "longitude" in check(longitude="500")


def test_unknown_water_level_is_rejected():
    assert "water_level" in check(water_level="ocean")


def test_short_description_is_rejected():
    assert "description" in check(description="wet")


def test_bad_date_format_is_rejected():
    assert "observed_at" in check(observed_at="yesterday")


def test_registration_valid():
    assert validate_registration("juan_test", "longpassword", False) == {}


def test_registration_short_password():
    assert "password" in validate_registration("juan_test", "short", False)


def test_registration_duplicate_username():
    errors = validate_registration("juan_test", "longpassword", True)
    assert "username" in errors


def test_profile_blank_barangay():
    errors = validate_profile("Juan Dela Cruz", "Baao", "")
    assert "barangay" in errors
