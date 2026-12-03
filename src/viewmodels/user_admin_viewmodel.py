"""Admin-only rules for managing user accounts. No Flet imports here."""

import logging
import sqlite3

from viewmodels.observable import Observable

logger = logging.getLogger(__name__)

ROLES = ("resident", "staff", "admin")
ADMIN_ONLY = "Only administrators can manage users."
OWN_ACCOUNT = "You cannot change your own role or deactivate yourself."
LAST_ADMIN = "You cannot remove the last administrator."
DB_ERROR = "Something went wrong. Please try again."


class UserAdminViewModel(Observable):
    """Lets administrators change roles and (de)activate accounts."""

    def __init__(self, user_repo, auth):
        super().__init__()
        self._users = user_repo
        self._auth = auth

    @property
    def is_admin(self) -> bool:
        user = self._auth.current_user
        return user is not None and user["role"] == "admin"

    @property
    def users(self):
        """All accounts, or an empty list for non-admins."""
        return self._users.list_all() if self.is_admin else []

    def _check(self, user_id):
        """Return an error message if this user may not be changed, else None."""
        if not self.is_admin:
            return ADMIN_ONLY
        if user_id == self._auth.current_user["id"]:
            return OWN_ACCOUNT
        return None

    def set_role(self, user_id, role) -> str | None:
        """Change a user's role. Returns None on success or a message."""
        error = self._check(user_id)
        if error:
            return error
        if role not in ROLES:
            return "Unknown role."
        target = self._users.get(user_id)
        if target is None:
            return "That user no longer exists."
        if target["role"] == "admin" and self._users.count_active_admins() <= 1:
            return LAST_ADMIN
        try:
            self._users.set_role(user_id, role)
        except sqlite3.Error:
            logger.exception("Could not change role")
            return DB_ERROR
        self.notify()
        return None

    def set_active(self, user_id, active) -> str | None:
        """Activate or deactivate an account."""
        error = self._check(user_id)
        if error:
            return error
        target = self._users.get(user_id)
        if target is None:
            return "That user no longer exists."
        if (
            not active
            and target["role"] == "admin"
            and self._users.count_active_admins() <= 1
        ):
            return LAST_ADMIN
        try:
            self._users.set_active(user_id, active)
        except sqlite3.Error:
            logger.exception("Could not change account status")
            return DB_ERROR
        self.notify()
        return None