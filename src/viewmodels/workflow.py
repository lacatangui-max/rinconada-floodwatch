"""Report status workflow. Allowed transitions are enforced here."""

STATUSES = ["submitted", "under_review", "verified", "rejected", "archived"]

TRANSITIONS = {
    "submitted": {"under_review", "rejected"},
    "under_review": {"verified", "rejected"},
    "verified": {"archived"},
    "rejected": {"submitted"},
    "archived": set(),
}


def can_transition(current: str, new: str) -> bool:
    """Return True if a report may move from current to new."""
    return new in TRANSITIONS.get(current, set())


def allowed_next(current: str) -> list[str]:
    """Return the statuses a report may move to, in a stable order."""
    return [s for s in STATUSES if can_transition(current, s)]