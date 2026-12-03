"""Shared state and rules for flood reports. No Flet imports here."""

import logging
import sqlite3

from viewmodels.observable import Observable
from viewmodels.validation import validate_report
from viewmodels.workflow import allowed_next, can_transition

logger = logging.getLogger(__name__)

STAFF_ROLES = ("staff", "admin")
FILTER_KEYS = (
    "text",
    "status",
    "water_level",
    "date_from",
    "date_to",
    "municipality",
    "barangay",
)
LOGIN_MESSAGE = "Please log in first."
SAVE_ERROR = "Something went wrong while saving. Please try again."
STAFF_ONLY = "Only authorized staff can review reports."


class ReportViewModel(Observable):
    """State and rules for reports, shared by the map, list, and summary views."""

    def __init__(self, report_repo, auth):
        super().__init__()
        self._repo = report_repo
        self._auth = auth
        self.filters = dict.fromkeys(FILTER_KEYS)
        self._undo_stack = []
        auth.subscribe(self._on_auth_changed)

    def _on_auth_changed(self):
        """A different person logged in or out: forget undo history and refresh."""
        self._undo_stack.clear()
        self.notify()

    # ----- who is allowed to do what -----

    @property
    def is_staff(self) -> bool:
        user = self._auth.current_user
        return user is not None and user["role"] in STAFF_ROLES

    def _can_modify(self, report) -> bool:
        user = self._auth.current_user
        if user is None:
            return False
        return self.is_staff or report["user_id"] == user["id"]

    # ----- reading -----

    @property
    def reports(self):
        """Reports that match the current filters."""
        try:
            return self._repo.search(**self.filters)
        except sqlite3.Error:
            logger.exception("Could not load reports")
            return []

    @property
    def total_reports(self) -> int:
        return len(self._repo.search())

    @property
    def count_by_status(self) -> dict:
        """Derived state: counts per status, computed fresh every time."""
        return self._count("status")

    @property
    def count_by_water_level(self) -> dict:
        return self._count("water_level")

    def _count(self, column) -> dict:
        counts = {}
        for row in self._repo.search():
            counts[row[column]] = counts.get(row[column], 0) + 1
        return counts

    def allowed_next_statuses(self, report_id) -> list:
        """Statuses the current user may move this report to."""
        if not self.is_staff:
            return []
        report = self._repo.get(report_id)
        return allowed_next(report["status"]) if report else []

    def history(self, report_id):
        """Review history of a report, oldest first."""
        return self._repo.list_actions(report_id)

    # ----- filters -----

    def set_filter(self, **changes) -> None:
        for key, value in changes.items():
            if key in FILTER_KEYS:
                self.filters[key] = value or None
        self.notify()

    def clear_filters(self) -> None:
        self.filters = dict.fromkeys(FILTER_KEYS)
        self.notify()

    # ----- commands -----

    def submit_report(
        self,
        location_name,
        latitude,
        longitude,
        water_level,
        description,
        observed_at,
        photo_path=None,
        municipality=None,
        barangay=None,
    ) -> dict:
        """Save a new report. Returns {field: message}; empty means success."""
        user = self._auth.current_user
        if user is None:
            return {"_form": LOGIN_MESSAGE}
        errors = validate_report(
            location_name,
            latitude,
            longitude,
            water_level,
            description,
            observed_at,
            municipality,
            barangay,
        )
        if errors:
            return errors
        try:
            self._repo.add(
                user["id"],
                location_name.strip(),
                float(latitude),
                float(longitude),
                observed_at,
                water_level,
                description.strip(),
                photo_path,
                municipality or "",
                barangay or "",
            )
        except sqlite3.Error:
            logger.exception("Could not save report")
            return {"_form": SAVE_ERROR}
        self.notify()
        return {}

    def edit_report(
        self,
        report_id,
        location_name,
        latitude,
        longitude,
        water_level,
        description,
        observed_at,
        photo_path=None,
        municipality=None,
        barangay=None,
    ) -> dict:
        """Change a report. Owners and staff may edit."""
        report = self._repo.get(report_id)
        if report is None or report["is_deleted"]:
            return {"_form": "That report no longer exists."}
        if not self._can_modify(report):
            return {"_form": "You can only edit your own reports."}
        errors = validate_report(
            location_name,
            latitude,
            longitude,
            water_level,
            description,
            observed_at,
            municipality,
            barangay,
        )
        if errors:
            return errors
        try:
            self._repo.update(
                report_id,
                location_name.strip(),
                float(latitude),
                float(longitude),
                observed_at,
                water_level,
                description.strip(),
                photo_path,
                municipality or "",
                barangay or "",
            )
        except sqlite3.Error:
            logger.exception("Could not update report")
            return {"_form": SAVE_ERROR}
        self.notify()
        return {}

    def delete_report(self, report_id) -> str | None:
        """Soft-delete a report. Returns None on success or an error message."""
        report = self._repo.get(report_id)
        if report is None or report["is_deleted"]:
            return "That report no longer exists."
        if not self._can_modify(report):
            return "You can only delete your own reports."
        try:
            self._repo.set_deleted(report_id, True)
        except sqlite3.Error:
            logger.exception("Could not delete report")
            return SAVE_ERROR
        self._undo_stack.append(("delete", report_id, None))
        self.notify()
        return None

    def change_status(self, report_id, new_status, note=None) -> str | None:
        """Move a report through the workflow. Staff only."""
        if not self.is_staff:
            return STAFF_ONLY
        report = self._repo.get(report_id)
        if report is None or report["is_deleted"]:
            return "That report no longer exists."
        old_status = report["status"]
        if not can_transition(old_status, new_status):
            return f"A {old_status} report cannot become {new_status}."
        try:
            self._repo.update_status(report_id, new_status)
            self._repo.add_action(
                report_id, self._auth.current_user["id"], new_status, note
            )
        except sqlite3.Error:
            logger.exception("Could not change status")
            return SAVE_ERROR
        self._undo_stack.append(("status", report_id, old_status))
        self.notify()
        return None

    def undo(self) -> str | None:
        """Reverse the last delete or status change, in the database too."""
        if not self._undo_stack:
            return "Nothing to undo."
        kind, report_id, previous = self._undo_stack.pop()
        try:
            if kind == "delete":
                self._repo.set_deleted(report_id, False)
            else:
                self._repo.update_status(report_id, previous)
                self._repo.add_action(
                    report_id,
                    self._auth.current_user["id"],
                    "undo",
                    f"Restored status to {previous}",
                )
        except sqlite3.Error:
            logger.exception("Could not undo")
            return SAVE_ERROR
        self.notify()
        return None

    @property
    def can_undo(self) -> bool:
        return bool(self._undo_stack)