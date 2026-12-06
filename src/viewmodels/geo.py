
"""Place name and verified map position for a report.

Residents select a municipality and barangay. Coordinates are only
returned when an exact verified barangay location is available.
"""

from constants import BARANGAY_COORDINATES


def location_label(municipality, barangay) -> str:
    """Return 'Barangay, Municipality', leaving out empty parts."""
    parts = [(barangay or "").strip(), (municipality or "").strip()]
    return ", ".join(part for part in parts if part)


def coordinates_for(municipality, barangay):
    """Return verified (latitude, longitude), or None if unavailable."""
    municipality = (municipality or "").strip()
    barangay = (barangay or "").strip()

    if not municipality or not barangay:
        return None

    return BARANGAY_COORDINATES.get((municipality, barangay))
