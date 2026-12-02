import sqlite3

import pytest


def make_report(repo, user_id, **overrides):
    data = {
        "user_id": user_id,
        "location_name": "Nabua Poblacion",
        "latitude": 13.41,
        "longitude": 123.37,
        "observed_at": "2026-12-01 10:00",
        "water_level": "knee",
        "description": "Road is flooded near the market",
    }
    data.update(overrides)
    return repo.add(**data)


def test_add_and_get_report(report_repo, user_id):
    report_id = make_report(report_repo, user_id)
    report = report_repo.get(report_id)
    assert report["location_name"] == "Nabua Poblacion"
    assert report["status"] == "submitted"


def test_search_by_text(report_repo, user_id):
    make_report(report_repo, user_id, location_name="Baao Centro")
    make_report(report_repo, user_id, location_name="Buhi Lakeside")
    results = report_repo.search(text="Baao")
    assert len(results) == 1
    assert results[0]["location_name"] == "Baao Centro"


def test_filter_by_status_and_water_level(report_repo, user_id):
    first = make_report(report_repo, user_id, water_level="ankle")
    make_report(report_repo, user_id, water_level="waist")
    report_repo.update_status(first, "verified")
    assert len(report_repo.search(status="verified")) == 1
    assert len(report_repo.search(water_level="waist")) == 1


def test_filter_by_date_range(report_repo, user_id):
    make_report(report_repo, user_id, observed_at="2026-11-01 08:00")
    make_report(report_repo, user_id, observed_at="2026-12-01 08:00")
    results = report_repo.search(date_from="2026-12-01 00:00")
    assert len(results) == 1


def test_soft_delete_hides_and_restore_shows(report_repo, user_id):
    report_id = make_report(report_repo, user_id)
    report_repo.set_deleted(report_id, True)
    assert report_repo.search() == []
    report_repo.set_deleted(report_id, False)
    assert len(report_repo.search()) == 1


def test_update_report_fields(report_repo, user_id):
    report_id = make_report(report_repo, user_id)
    report_repo.update(
        report_id, "Iriga Market", 13.42, 123.41,
        "2026-12-02 09:00", "chest", "Water rising fast near the market",
    )
    report = report_repo.get(report_id)
    assert report["location_name"] == "Iriga Market"
    assert report["water_level"] == "chest"


def test_search_values_are_not_treated_as_sql(report_repo, user_id):
    make_report(report_repo, user_id)
    results = report_repo.search(text="'; DROP TABLE reports; --")
    assert results == []
    assert len(report_repo.search()) == 1


def test_deleting_user_removes_their_reports(conn, report_repo, user_id):
    make_report(report_repo, user_id)
    conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
    conn.commit()
    assert report_repo.search() == []


def test_add_and_list_actions(report_repo, user_repo, user_id):
    reviewer = user_repo.add("staff_test", "hash", "salt", "staff")
    report_id = make_report(report_repo, user_id)
    report_repo.add_action(report_id, reviewer, "under_review", "Checking photo")
    actions = report_repo.list_actions(report_id)
    assert len(actions) == 1
    assert actions[0]["action"] == "under_review"


def test_action_needs_real_report(report_repo, user_id):
    with pytest.raises(sqlite3.IntegrityError):
        report_repo.add_action(999, user_id, "verified")

def test_filter_by_date_to(report_repo, user_id):
    make_report(report_repo, user_id, observed_at="2026-11-01 08:00")
    make_report(report_repo, user_id, observed_at="2026-12-01 08:00")
    results = report_repo.search(date_to="2026-11-30 23:59")
    assert len(results) == 1