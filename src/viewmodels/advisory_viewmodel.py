"""Rules for official advisories. No Flet imports here."""

import logging
import sqlite3

from constants import ALL_MUNICIPALITIES, MUNICIPALITIES
from viewmodels.observable import Observable

logger = logging.getLogger(__name__)

STAFF_ROLES = ("staff", "admin")
STAFF_ONLY = "Only authorized staff can post advisories."


class AdvisoryViewModel(Observable):
    """Posts and reads official advisories, kept apart from community reports."""

    def __init__(self, advisory_repo, auth):
        super().__init__()
        self._repo = advisory_repo
        self._auth = auth

    @property
    def can_post(self) -> bool:
        user = self._auth.current_user
        return user is not None and user["role"] in STAFF_ROLES

    def post(self, title, message, municipality) -> dict:
        """Publish an advisory. Returns {field: message}; empty means success."""
        if not self.can_post:
            return {"_form": STAFF_ONLY}
        errors = {}
        if not title or not title.strip():
            errors["title"] = "Please enter a title."
        if not message or not message.strip():
            errors["message"] = "Please enter the message."
        if municipality not in MUNICIPALITIES + [ALL_MUNICIPALITIES]:
            errors["municipality"] = "Please choose a municipality."
        if errors:
            return errors
        try:
            self._repo.add(
                title.strip(),
                message.strip(),
                municipality,
                self._auth.current_user["id"],
            )
        except sqlite3.Error:
            logger.exception("Could not post advisory")
            return {"_form": "Something went wrong. Please try again."}
        self.notify()
        return {}

    def latest_for(self, municipality):
        """Return the newest active advisory for a municipality, or None."""
        try:
            return self._repo.latest_for(municipality)
        except sqlite3.Error:
            logger.exception("Could not load advisory")
            return None

    @property
    def live_count(self) -> int:
        return self._repo.count_live()