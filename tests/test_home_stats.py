"""Tests for the staff Home numbers and the role counts."""

import pytest

from viewmodels.home_stats_viewmodel import HomeStatsViewModel

CLOSED = {"verified", "rejected", "archived"}


class FakeAdvisories:
    def count_live(self):
        return 2


@pytest.fixture
def stats_vm(user_repo, report_repo):
    return HomeStatsViewModel(user_repo, report_repo, FakeAdvisories(), closed=CLOSED)


def add_report(report_repo, user_id, observed_at, level="ankle"):
    return report_repo.add(
        user_id, "Test place", None, None, observed_at, level, "Test description"
    )


def test_count_by_role(make_user, user_repo):
    assert user_repo.count_by_role() == {"resident": 0, "staff": 0, "admin": 0}
    make_user("a@example.com", role="resident")
    make_user("b@example.com", role="resident")
    make_user("c@example.com", role="staff")
    make_user("d@example.com", role="admin")
    assert user_repo.count_by_role() == {"resident": 2, "staff": 1, "admin": 1}


def test_summary_with_no_reports(stats_vm):
    stats, oldest = stats_vm.summary()
    assert oldest is None
    assert stats["pending"] == 0
    assert stats["reports"] == 0
    assert stats["advisories"] == 2


def test_summary_counts_and_oldest_pending(stats_vm, report_repo, user_id):
    old = add_report(report_repo, user_id, "2026-12-01 08:00")
    done = add_report(report_repo, user_id, "2026-12-02 08:00")
    add_report(report_repo, user_id, "2026-12-03 08:00")
    report_repo.update_status(done, "verified")

    stats, oldest = stats_vm.summary()
    assert stats["reports"] == 3
    assert stats["verified"] == 1
    assert stats["pending"] == 2
    assert stats["users"]["resident"] == 1
    assert oldest["id"] == old
    assert oldest["name"] == "juan_test"