"""Login state and account rules. No Flet imports here."""

import logging
import sqlite3

from viewmodels.observable import Observable
from viewmodels.security import hash_password, verify_password
from viewmodels.validation import (
    validate_contact,
    validate_profile,
    validate_registration,
)

logger = logging.getLogger(__name__)

BAD_LOGIN = "Invalid email/phone number or password."
INACTIVE = "This account is deactivated. Contact an administrator."
DB_ERROR = "Something went wrong. Please try again."
ADMIN_EXISTS = "An administrator account already exists."

class AuthViewModel(Observable):
    """Registers residents, logs users in and out, and holds the current user."""

    def __init__(self, user_repo):
        super().__init__()
        self._users = user_repo
        self.current_user = None

    @property
    def is_logged_in(self) -> bool:
        return self.current_user is not None

    def register(self, username, password, profile=None) -> dict:
        """Create a resident account. Returns {field: message}; empty means success.

        username is the email or phone number. profile is an optional dict with
        full_name, municipality and barangay. When it is given, the contact
        format and the profile fields are checked as well.
        """
        username = (username or "").strip()
        try:
            taken = self._users.username_exists(username)
            errors = validate_registration(username, password, taken)
            if profile is not None:
                extra = {**validate_contact(username), **validate_profile(**profile)}
                for field, message in extra.items():
                    errors.setdefault(field, message)
            if errors:
                return errors
            salt, digest = hash_password(password)
            self._users.add(username, digest, salt, "resident", **(profile or {}))
        except sqlite3.Error:
            logger.exception("Could not register user")
            return {"_form": DB_ERROR}
        return {}

    def needs_first_admin(self) -> bool:
        """True when the database has no administrator yet (first launch)."""
        try:
            return not self._users.has_admin()
        except sqlite3.Error:
            logger.exception("Could not check for an administrator")
            return False

    def create_first_admin(
        self, username, password, confirm_password, full_name
    ) -> dict:
        """Create the very first administrator. Returns {field: message}.

        Refuses to run if any administrator already exists, so this cannot
        be used later to create extra admins.
        """
        username = (username or "").strip()
        full_name = (full_name or "").strip()
        try:
            if self._users.has_admin():
                return {"_form": ADMIN_EXISTS}
            taken = self._users.username_exists(username)
            errors = validate_registration(username, password, taken)
            for field, message in validate_contact(username).items():
                errors.setdefault(field, message)
            if not full_name:
                errors["full_name"] = "Please enter your full name."
            if password != confirm_password:
                errors.setdefault("confirm_password", "The passwords do not match.")
            if errors:
                return errors
            salt, digest = hash_password(password)
            self._users.add(username, digest, salt, "admin", full_name=full_name)
        except sqlite3.Error:
            logger.exception("Could not create the first administrator")
            return {"_form": DB_ERROR}
        return {}

    def login(self, username, password) -> str | None:
        """Return None on success, or a friendly error message."""
        try:
            user = self._users.get_by_username((username or "").strip())
        except sqlite3.Error:
            logger.exception("Could not look up user")
            return DB_ERROR
        if user is None or not verify_password(
            password or "", user["salt"], user["password_hash"]
        ):
            return BAD_LOGIN
        if not user["is_active"]:
            return INACTIVE
        self.current_user = user
        self.notify()
        return None

    def change_password(
        self,
        current_password,
        new_password,
        confirm_password,
    ) -> str | None:
        """Change the logged-in user's password."""
        if self.current_user is None:
            return "You must be logged in to change your password."

        if not verify_password(
            current_password or "",
            self.current_user["salt"],
            self.current_user["password_hash"],
        ):
            return "Your current password is incorrect."

        if not new_password or len(new_password) < 8:
            return "Your new password must be at least 8 characters."

        if new_password != confirm_password:
            return "The new passwords do not match."

        try:
            salt, digest = hash_password(new_password)

            self._users.update_password(
                self.current_user["username"],
                digest,
                salt,
            )

            self.current_user = self._users.get_by_username(
                self.current_user["username"]
            )

        except sqlite3.Error:
            logger.exception("Could not change password")
            return DB_ERROR

        self.notify()
        return None

    def update_profile(self, username, full_name, municipality, barangay) -> dict:
        """Let the logged-in user edit their own info. Returns {field: message}."""
        user = self.current_user
        if user is None:
            return {"_form": "You must be logged in to edit your info."}

        username = (username or "").strip()
        full_name = (full_name or "").strip()
        municipality = (municipality or "").strip()
        barangay = (barangay or "").strip()

        errors = {}
        try:
            if username != user["username"]:
                errors.update(validate_contact(username))
                if not errors and self._users.username_exists(username):
                    errors["username"] = "That email or phone number is already in use."

            current = {
                "municipality": user["municipality"] or "",
                "barangay": user["barangay"] or "",
            }
            new = {"municipality": municipality, "barangay": barangay}
            profile_errors = validate_profile(
                full_name=full_name, municipality=municipality, barangay=barangay
            )
            for field, message in profile_errors.items():
                # Don't block saving a name or contact change because of an
                # old location value the user did not touch.
                if field in current and current[field] == new[field]:
                    continue
                errors.setdefault(field, message)
            if errors:
                return errors

            self._users.update_profile(
                user["id"], username, full_name, municipality, barangay
            )
            self.current_user = self._users.get(user["id"])
        except sqlite3.Error:
            logger.exception("Could not update profile")
            return {"_form": DB_ERROR}

        self.notify()
        return {}

    def logout(self) -> None:
        self.current_user = None
        self.notify()