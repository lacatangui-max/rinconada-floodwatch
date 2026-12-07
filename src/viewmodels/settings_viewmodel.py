"""Saved preferences for the logged-in user. No Flet imports here."""

import logging
import sqlite3

from constants import MUNICIPALITIES

logger = logging.getLogger(__name__)

DARK_KEY = "dark_mode"
MUNICIPALITY_KEY = "default_municipality"


class SettingsViewModel:
    """Loads and saves the current user's preferences."""

    def __init__(self, settings_repo, auth_vm):
        self._settings = settings_repo
        self._auth = auth_vm

    def _key(self, name: str) -> str | None:
        """Settings are stored per user, e.g. 'dark_mode:5'."""
        user = self._auth.current_user
        if user is None:
            return None
        return f"{name}:{user['id']}"

    def dark_mode(self) -> bool:
        """True if the user saved dark mode. Defaults to light."""
        key = self._key(DARK_KEY)
        if key is None:
            return False
        try:
            return self._settings.get(key, "0") == "1"
        except sqlite3.Error:
            logger.exception("Could not read the dark mode setting")
            return False

    def set_dark_mode(self, enabled: bool) -> bool:
        """Save the dark mode choice. Returns True if it was saved."""
        key = self._key(DARK_KEY)
        if key is None:
            return False
        try:
            self._settings.set(key, "1" if enabled else "0")
        except sqlite3.Error:
            logger.exception("Could not save the dark mode setting")
            return False
        return True

    def default_municipality(self) -> str | None:
        """The saved default municipality, or None if none was chosen."""
        key = self._key(MUNICIPALITY_KEY)
        if key is None:
            return None
        try:
            value = self._settings.get(key)
        except sqlite3.Error:
            logger.exception("Could not read the default municipality")
            return None
        return value if value in MUNICIPALITIES else None

    def set_default_municipality(self, municipality: str) -> bool:
        """Save the default municipality. Returns True if it was saved."""
        key = self._key(MUNICIPALITY_KEY)
        if key is None or municipality not in MUNICIPALITIES:
            return False
        try:
            self._settings.set(key, municipality)
        except sqlite3.Error:
            logger.exception("Could not save the default municipality")
            return False
        return True