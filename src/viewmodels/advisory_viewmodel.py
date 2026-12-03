"""Rules for official advisories. No Flet imports here."""

import logging
import sqlite3

from constants import ALL_MUNICIPALITIES, MUNICIPALITIES
from viewmodels.observable import Observable

logger = logging.getLogger(__name__)

STAFF_ROLES = ("staff", "admin")
STAFF_ONLY = "Only authorized staff can post advisories."
STAFF_ONLY_MANAGE = "Only authorized staff can manage advisories."
GENERIC_ERROR = "Something went wrong. Please try again."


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

    @staticmethod
    def _validate(title, message, municipality) -> dict:
        errors = {}
        if not title or not title.strip():
            errors["title"] = "Please enter a title."
        if not message or not message.strip():
            errors["message"] = "Please enter the message."
        if municipality not in MUNICIPALITIES + [ALL_MUNICIPALITIES]:
            errors["municipality"] = "Please choose a municipality."
        return errors

    def post(self, title, message, municipality) -> dict:
        """Publish an advisory. Returns {field: message}; empty means success."""
        if not self.can_post:
            return {"_form": STAFF_ONLY}
        errors = self._validate(title, message, municipality)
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
            return {"_form": GENERIC_ERROR}
        self.notify()
        return {}

    def edit(self, advisory_id, title, message, municipality) -> dict:
        """Edit an advisory. Returns {field: message}; empty means success."""
        if not self.can_post:
            return {"_form": STAFF_ONLY_MANAGE}
        errors = self._validate(title, message, municipality)
        if errors:
            return errors
        try:
            changed = self._repo.update(
                advisory_id, title.strip(), message.strip(), municipality
            )
        except sqlite3.Error:
            logger.exception("Could not edit advisory")
            return {"_form": GENERIC_ERROR}
        if not changed:
            return {"_form": "That advisory no longer exists."}
        self.notify()
        return {}

    def set_active(self, advisory_id, active: bool):
        """Hide or show an advisory. Returns None on success, else a message."""
        if not self.can_post:
            return STAFF_ONLY_MANAGE
        try:
            if active:
                self._repo.activate(advisory_id)
            else:
                self._repo.deactivate(advisory_id)
        except sqlite3.Error:
            logger.exception("Could not change advisory visibility")
            return GENERIC_ERROR
        self.notify()
        return None

    def latest_for(self, municipality):
        """Return the newest active advisory for a municipality, or None."""
        try:
            return self._repo.latest_for(municipality)
        except sqlite3.Error:
            logger.exception("Could not load advisory")
            return None

    def advisories_for(self, municipality):
        """Return active advisories a resident should see."""
        try:
            return self._repo.list_active_for(municipality)
        except sqlite3.Error:
            logger.exception("Could not load advisories")
            return []

    def all_advisories(self):
        """Return every advisory for staff management; [] for non-staff."""
        if not self.can_post:
            return []
        try:
            return self._repo.list_all()
        except sqlite3.Error:
            logger.exception("Could not load advisories")
            return []

    @property
    def live_count(self) -> int:
        return self._repo.count_live()