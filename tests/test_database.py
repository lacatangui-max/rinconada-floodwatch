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
def test_reports_allow_missing_coordinates(conn):
    user = conn.execute(
        "SELECT id FROM users LIMIT 1"
    ).fetchone()

    if user is None:
        pytest.skip("No user available for this test")

    conn.execute(
        """
        INSERT INTO reports (
            user_id, location_name, latitude, longitude,
            observed_at, water_level, description
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (
            user["id"],
            "Santo Niño, Iriga City",
            None,
            None,
            "2026-12-05 10:00",
            "knee",
            "Floodwater observed near the residential road",
        ),
    )
    conn.commit()

    report = conn.execute(
        "SELECT latitude, longitude FROM reports ORDER BY id DESC LIMIT 1"
    ).fetchone()

    assert report["latitude"] is None
    assert report["longitude"] is None