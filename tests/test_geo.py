
import constants
from viewmodels.geo import coordinates_for, location_label
from viewmodels.validation import validate_report


def test_label_joins_barangay_and_municipality():
    assert location_label("Baao", "San Miguel") == "San Miguel, Baao"


def test_label_skips_empty_parts():
    assert location_label("Baao", "  ") == "Baao"
    assert location_label(None, None) == ""


def test_unknown_municipality_has_no_coordinates():
    assert coordinates_for("Atlantis", "Anywhere") is None
    assert coordinates_for(None, "Anywhere") is None


def test_missing_barangay_has_no_coordinates():
    assert coordinates_for("Nabua", "") is None


def test_unverified_barangay_has_no_coordinates():
    assert coordinates_for("Baao", "San Miguel") is None


def test_exact_barangay_coordinates_are_used(monkeypatch):
    monkeypatch.setitem(
        constants.BARANGAY_COORDINATES,
        ("Baao", "San Miguel"),
        (13.5, 123.3),
    )
    assert coordinates_for("Baao", "San Miguel") == (13.5, 123.3)


def test_report_without_coordinates_passes_validation():
    errors = validate_report(
        location_label("Nabua", "Poblacion"),
        None,
        None,
        "knee",
        "Road is flooded near the market",
        "2026-12-01 10:00",
        "Nabua",
        "Poblacion",
    )
    assert errors == {}


def test_report_with_only_one_coordinate_is_rejected():
    errors = validate_report(
        "Poblacion, Nabua",
        13.4,
        None,
        "knee",
        "Road is flooded near the market",
        "2026-12-01 10:00",
        "Nabua",
        "Poblacion",
    )
    assert "latitude" in errors
    assert "longitude" in errors
