import sqlite3

import pytest


def test_schema_creates_all_tables(conn):
    rows = conn.execute(
        "SELECT name FROM sqlite_master WHERE type = 'table'"
    ).fetchall()
    names = {row["name"] for row in rows}
    assert {"users", "reports", "verification_actions", "settings"} <= names


def test_foreign_key_is_enforced(conn):
    with pytest.raises(sqlite3.IntegrityError):
        conn.execute(
            "INSERT INTO reports (user_id, location_name, latitude, longitude, "
            "observed_at, water_level, description) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (999, "Nabua", 13.4, 123.37, "2026-12-01 10:00", "knee", "Road flooded"),
        )