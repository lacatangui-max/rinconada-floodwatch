"""All database access for user accounts."""

import sqlite3


class UserRepository:
    """Reads and writes rows in the users table."""

    def __init__(self, conn: sqlite3.Connection):
        self._conn = conn

    def add(self, username, password_hash, salt, role="resident") -> int:
        """Insert a user and return the new id."""
        cur = self._conn.execute(
            "INSERT INTO users (username, password_hash, salt, role) "
            "VALUES (?, ?, ?, ?)",
            (username, password_hash, salt, role),
        )
        self._conn.commit()
        return cur.lastrowid

    def get(self, user_id: int):
        """Return one user row, or None."""
        return self._conn.execute(
            "SELECT * FROM users WHERE id = ?", (user_id,)
        ).fetchone()

    def get_by_username(self, username: str):
        """Return one user row by username, or None."""
        return self._conn.execute(
            "SELECT * FROM users WHERE username = ?", (username,)
        ).fetchone()

    def username_exists(self, username: str) -> bool:
        """Return True if the username is already taken."""
        return self.get_by_username(username) is not None

    def list_all(self):
        """Return all users, ordered by username."""
        return self._conn.execute(
            "SELECT * FROM users ORDER BY username"
        ).fetchall()