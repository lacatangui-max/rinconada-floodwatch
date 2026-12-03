"""All database access for official advisories."""

import sqlite3

from constants import ALL_MUNICIPALITIES


class AdvisoryRepository:
    """Reads and writes rows in the advisories table."""

    def __init__(self, conn: sqlite3.Connection):
        self._conn = conn

    def add(self, title, message, municipality, posted_by) -> int:
        """Insert an advisory and return the new id."""
        cur = self._conn.execute(
            "INSERT INTO advisories (title, message, municipality, posted_by) "
            "VALUES (?, ?, ?, ?)",
            (title, message, municipality, posted_by),
        )
        self._conn.commit()
        return cur.lastrowid

    def latest_for(self, municipality: str):
        """Return the newest active advisory for a municipality (or for all)."""
        return self._conn.execute(
            "SELECT * FROM advisories WHERE is_active = 1 "
            "AND municipality IN (?, ?) ORDER BY id DESC LIMIT 1",
            (municipality, ALL_MUNICIPALITIES),
        ).fetchone()

    def count_live(self) -> int:
        """Return how many advisories are active."""
        row = self._conn.execute(
            "SELECT COUNT(*) AS n FROM advisories WHERE is_active = 1"
        ).fetchone()
        return row["n"]

    def deactivate(self, advisory_id: int) -> None:
        """Hide an advisory without deleting it."""
        self._conn.execute(
            "UPDATE advisories SET is_active = 0 WHERE id = ?", (advisory_id,)
        )
        self._conn.commit()