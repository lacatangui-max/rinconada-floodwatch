
"""SQLite connection and schema for Rinconada FloodWatch."""

import logging
import sqlite3

logger = logging.getLogger(__name__)

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL,
    salt TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('resident', 'staff', 'admin')),
    full_name TEXT NOT NULL DEFAULT '',
    municipality TEXT NOT NULL DEFAULT '',
    barangay TEXT NOT NULL DEFAULT '',
    is_active INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE IF NOT EXISTS reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    location_name TEXT NOT NULL,
    municipality TEXT NOT NULL DEFAULT '',
    barangay TEXT NOT NULL DEFAULT '',
    latitude REAL,
    longitude REAL,
    observed_at TEXT NOT NULL,
    water_level TEXT NOT NULL,
    description TEXT NOT NULL,
    photo_path TEXT,
    status TEXT NOT NULL DEFAULT 'submitted',
    is_deleted INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS verification_actions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    report_id INTEGER NOT NULL REFERENCES reports(id) ON DELETE CASCADE,
    reviewer_id INTEGER NOT NULL REFERENCES users(id),
    action TEXT NOT NULL,
    note TEXT,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS advisories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    message TEXT NOT NULL,
    municipality TEXT NOT NULL,
    posted_by INTEGER NOT NULL REFERENCES users(id),
    is_active INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);
"""


def connect(db_path) -> sqlite3.Connection:
    """Open a connection with foreign keys enforced."""
    try:
        conn = sqlite3.connect(db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn
    except sqlite3.Error:
        logger.exception("Failed to connect to database: %s", db_path)
        raise


def migrate_report_coordinates(conn: sqlite3.Connection) -> None:
    """Make report coordinates nullable and remove unverified old positions."""

    columns = {
        row["name"]: row
        for row in conn.execute("PRAGMA table_info(reports)").fetchall()
    }

    if not columns:
        logger.warning("Reports table does not exist; coordinate migration skipped.")
        return

    if "latitude" not in columns or "longitude" not in columns:
        raise RuntimeError(
            "Cannot migrate reports: latitude or longitude column is missing."
        )

    # If the columns are already nullable, no table rebuild is needed.
    if not columns["latitude"]["notnull"] and not columns["longitude"]["notnull"]:
        logger.info("Report coordinate columns already allow NULL.")
        return

    logger.info("Migrating report coordinates to allow NULL values.")

    # Preserve explicitly created indexes and triggers.
    objects = conn.execute("""
        SELECT sql
        FROM sqlite_master
        WHERE tbl_name = 'reports'
          AND type IN ('index', 'trigger')
          AND sql IS NOT NULL
    """).fetchall()

    # PRAGMA foreign_keys must be changed outside a transaction.
    conn.commit()
    conn.execute("PRAGMA foreign_keys = OFF")

    try:
        conn.execute("BEGIN IMMEDIATE")

        conn.execute("""
            CREATE TABLE reports_new (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL
                    REFERENCES users(id) ON DELETE CASCADE,
                location_name TEXT NOT NULL,
                municipality TEXT NOT NULL DEFAULT '',
                barangay TEXT NOT NULL DEFAULT '',
                latitude REAL,
                longitude REAL,
                observed_at TEXT NOT NULL,
                water_level TEXT NOT NULL,
                description TEXT NOT NULL,
                photo_path TEXT,
                status TEXT NOT NULL DEFAULT 'submitted',
                is_deleted INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Preserve report data but discard the old unverified coordinates.
        conn.execute("""
            INSERT INTO reports_new (
                id,
                user_id,
                location_name,
                municipality,
                barangay,
                latitude,
                longitude,
                observed_at,
                water_level,
                description,
                photo_path,
                status,
                is_deleted,
                created_at
            )
            SELECT
                id,
                user_id,
                location_name,
                municipality,
                barangay,
                NULL,
                NULL,
                observed_at,
                water_level,
                description,
                photo_path,
                status,
                is_deleted,
                created_at
            FROM reports
        """)

        conn.execute("DROP TABLE reports")
        conn.execute("ALTER TABLE reports_new RENAME TO reports")

        # Restore custom indexes and triggers.
        for row in objects:
            conn.execute(row["sql"])

        # Check that related tables still reference valid records.
        violations = conn.execute(
            "PRAGMA foreign_key_check"
        ).fetchall()

        if violations:
            raise RuntimeError(
                f"Foreign key violations after reports migration: {violations}"
            )

        conn.commit()
        logger.info(
            "Report coordinate migration completed successfully."
        )

    except Exception:
        conn.rollback()
        logger.exception("Report coordinate migration failed.")
        raise

    finally:
        conn.execute("PRAGMA foreign_keys = ON")


def init_db(conn: sqlite3.Connection) -> None:
    """Create tables and apply required database migrations."""
    try:
        conn.executescript(SCHEMA)
        conn.commit()

        # IMPORTANT: This call applies the migration to existing databases.
        migrate_report_coordinates(conn)

    except Exception:
        logger.exception("Failed to initialize or migrate database.")
        raise
