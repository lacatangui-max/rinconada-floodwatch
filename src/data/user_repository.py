"""All database access for user accounts."""

import sqlite3


class UserRepository:
    """Reads and writes rows in the users table."""

    def __init__(self, conn: sqlite3.Connection):
        self._conn = conn

    def add(
        self,
        username,
        password_hash,
        salt,
        role="resident",
        full_name="",
        municipality="",
        barangay="",
    ) -> int:
        """Insert a user and return the new id."""
        cur = self._conn.execute(
            "INSERT INTO users (username, password_hash, salt, role, "
            "full_name, municipality, barangay) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (username, password_hash, salt, role, full_name, municipality, barangay),
        )
        self._conn.commit()
        return cur.lastrowid

    def get(self, user_id: int):
        """Return one user row, or None."""
        return self._conn.execute(
            "SELECT * FROM users WHERE id = ?", (user_id,)
        ).fetchone()

    def get_by_username(self, username: str):
        """Return one user row by username (email or phone), or None."""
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

    def set_role(self, user_id: int, role: str) -> None:
        """Change a user's role."""
        self._conn.execute("UPDATE users SET role = ? WHERE id = ?", (role, user_id))
        self._conn.commit()

    def set_active(self, user_id: int, active: bool) -> None:
        """Activate or deactivate an account."""
        self._conn.execute(
            "UPDATE users SET is_active = ? WHERE id = ?", (1 if active else 0, user_id)
        )
        self._conn.commit()

    def count_active_admins(self) -> int:
        """Return how many active administrators exist."""
        row = self._conn.execute(
            "SELECT COUNT(*) AS n FROM users WHERE role = 'admin' AND is_active = 1"
        ).fetchone()
        return row["n"]
    
    def has_admin(self) -> bool:
        """Return True if at least one administrator account exists."""
        row = self._conn.execute(
            "SELECT 1 FROM users WHERE role = 'admin' LIMIT 1"
        ).fetchone()
        return row is not None


    def update_password(self, username: str, password_hash: str, salt: str) -> None:
        """Update an existing user's password."""
        self._conn.execute(
            "UPDATE users SET password_hash = ?, salt = ? WHERE username = ?",
            (password_hash, salt, username),
        )
        self._conn.commit()

    def update_profile(self, user_id, username, full_name, municipality, barangay) -> None:
        """Update a user's own contact and profile details."""
        self._conn.execute(
            "UPDATE users SET username = ?, full_name = ?, municipality = ?, "
            "barangay = ? WHERE id = ?",
            (username, full_name, municipality, barangay, user_id),
        )
        self._conn.commit()

    def count_by_role(self) -> dict:
        """Return how many users each role has."""
        counts = {"resident": 0, "staff": 0, "admin": 0}
        for row in self._conn.execute(
            "SELECT role, COUNT(*) AS n FROM users GROUP BY role"
        ):
            counts[row["role"]] = row["n"]
        return counts