"""Fixed lists used by forms, filters and the map."""

MUNICIPALITIES = ["Iriga City", "Baao", "Bato", "Bula", "Buhi", "Nabua"]
ALL_MUNICIPALITIES = "All municipalities"

WATER_LEVEL_LABELS = {
    "ankle": "Ankle",
    "knee": "Knee",
    "waist": "Waist",
    "above_waist": "Above waist",
    "neck_plus": "Neck+",
}

# Fill with the real barangays of each municipality (from your team).
BARANGAYS: dict[str, list[str]] = {name: [] for name in MUNICIPALITIES}

# Fill with (latitude, longitude) per barangay; credit the source in the README.
BARANGAY_COORDINATES: dict[tuple[str, str], tuple[float, float]] = {}