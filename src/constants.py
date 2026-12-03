"""Fixed lists used by forms, filters and the map."""

MUNICIPALITIES = ["Iriga City", "Baao", "Bato", "Bula", "Buhi", "Nabua"]

WATER_LEVELS = ["Ankle", "Knee", "Waist", "Above waist", "Neck+"]

# Fill with the real barangays of each municipality (ask your team).
BARANGAYS: dict[str, list[str]] = {name: [] for name in MUNICIPALITIES}

# Fill with (latitude, longitude) per barangay, and credit the source in the README.
BARANGAY_COORDINATES: dict[tuple[str, str], tuple[float, float]] = {}