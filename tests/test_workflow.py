import pytest

from viewmodels.workflow import allowed_next, can_transition


@pytest.mark.parametrize(
    "current, new",
    [
        ("submitted", "under_review"),
        ("under_review", "verified"),
        ("under_review", "rejected"),
        ("verified", "archived"),
        ("rejected", "submitted"),
    ],
)
def test_valid_transitions(current, new):
    assert can_transition(current, new) is True


@pytest.mark.parametrize(
    "current, new",
    [
        ("submitted", "verified"),
        ("verified", "submitted"),
        ("archived", "submitted"),
        ("rejected", "verified"),
    ],
)
def test_invalid_transitions(current, new):
    assert can_transition(current, new) is False


def test_archived_is_final():
    assert allowed_next("archived") == []


def test_allowed_next_from_submitted():
    assert allowed_next("submitted") == ["under_review", "rejected"]