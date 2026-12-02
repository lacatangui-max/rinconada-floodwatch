"""All database access for flood reports and verification actions."""

import sqlite3


class ReportRepository:
    """Reads and writes rows in the reports and verification_actions tables."""

    def __init__(self, conn: sqlite3.Connection):
        self._conn = conn

    def add(
        self,
        user_id,
        location_name,
        latitude,
        longitude,
        observed_at,
        water_level,
        description,
        photo_path=None,
    ) -> int:
        """Insert a report and return the new id."""
        cur = self._conn.execute(
            "INSERT INTO reports (user_id, location_name, latitude, longitude, "
            "observed_at, water_level, description, photo_path) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (
                user_id,
                location_name,
                latitude,
                longitude,
                observed_at,
                water_level,
                description,
                photo_path,
            ),
        )
        self._conn.commit()
        return cur.lastrowid

    def get(self, report_id: int):
        """Return one report row, or None."""
        return self._conn.execute(
            "SELECT * FROM reports WHERE id = ?", (report_id,)
        ).fetchone()

    def search(
        self,
        text=None,
        status=None,
        water_level=None,
        date_from=None,
        date_to=None,
    ):
        """Return non-deleted reports that match every filter given."""
        sql = "SELECT * FROM reports WHERE is_deleted = 0"
        params = []
        if text:
            sql += " AND (location_name LIKE ? OR description LIKE ?)"
            like = "%" + text + "%"
            params += [like, like]
        if status:
            sql += " AND status = ?"
            params.append(status)
        if water_level:
            sql += " AND water_level = ?"
            params.append(water_level)
        if date_from:
            sql += " AND observed_at >= ?"
            params.append(date_from)
        if date_to:
            sql += " AND observed_at <= ?"
            params.append(date_to)
        sql += " ORDER BY observed_at DESC"
        return self._conn.execute(sql, params).fetchall()

    def update(
        self,
        report_id,
        location_name,
        latitude,
        longitude,
        observed_at,
        water_level,
        description,
        photo_path=None,
    ) -> None:
        """Replace the editable fields of a report."""
        self._conn.execute(
            "UPDATE reports SET location_name = ?, latitude = ?, longitude = ?, "
            "observed_at = ?, water_level = ?, description = ?, photo_path = ? "
            "WHERE id = ?",
            (
                location_name,
                latitude,
                longitude,
                observed_at,
                water_level,
                description,
                photo_path,
                report_id,
            ),
        )
        self._conn.commit()

    def update_status(self, report_id: int, status: str) -> None:
        """Change a report's workflow status."""
        self._conn.execute(
            "UPDATE reports SET status = ? WHERE id = ?", (status, report_id)
        )
        self._conn.commit()

    def set_deleted(self, report_id: int, deleted: bool) -> None:
        """Soft-delete or restore a report (used for undo)."""
        self._conn.execute(
            "UPDATE reports SET is_deleted = ? WHERE id = ?",
            (1 if deleted else 0, report_id),
        )
        self._conn.commit()

    def add_action(self, report_id, reviewer_id, action, note=None) -> int:
        """Record a review action on a report."""
        cur = self._conn.execute(
            "INSERT INTO verification_actions (report_id, reviewer_id, action, note) "
            "VALUES (?, ?, ?, ?)",
            (report_id, reviewer_id, action, note),
        )
        self._conn.commit()
        return cur.lastrowid

    def list_actions(self, report_id: int):
        """Return the review history of a report, oldest first."""
        return self._conn.execute(
            "SELECT * FROM verification_actions WHERE report_id = ? ORDER BY id",
            (report_id,),
        ).fetchall()