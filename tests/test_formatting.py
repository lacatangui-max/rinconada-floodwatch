from datetime import datetime

from viewmodels.formatting import time_ago

NOW = datetime(2026, 12, 4, 12, 0)


def test_minutes():
    assert time_ago("2026-12-04 11:20", NOW) == "40 min ago"


def test_hours():
    assert time_ago("2026-12-04 09:00", NOW) == "3 hr ago"


def test_days():
    assert time_ago("2026-12-02 12:00", NOW) == "2 days ago"


def test_just_now_and_future():
    assert time_ago("2026-12-04 12:00", NOW) == "Just now"
    assert time_ago("2026-12-04 13:00", NOW) == "Just now"


def test_bad_value_is_returned_as_is():
    assert time_ago("not a date", NOW) == "not a date"