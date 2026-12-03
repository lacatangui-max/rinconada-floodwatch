from constants import MUNICIPALITIES, WATER_LEVEL_LABELS


def test_bula_is_included():
    assert "Bula" in MUNICIPALITIES
    assert len(MUNICIPALITIES) == 6


def test_water_levels_run_from_ankle_to_neck():
    keys = list(WATER_LEVEL_LABELS)
    assert keys[0] == "ankle"
    assert keys[-1] == "neck_plus"