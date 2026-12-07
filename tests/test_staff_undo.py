"""Tests for undoing staff review actions."""

import pytest


@pytest.fixture
def staff_login(auth_vm, make_user):
    password = make_user("staff@example.com", role="staff")
    assert auth_vm.login("staff@example.com", password) is None


def new_report(report_repo, user_id, when="2026-12-01 08:00"):
    return report_repo.add(
        user_id, "Test place", None, None, when, "ankle", "Test description"
    )


def test_nothing_to_undo_at_first(report_vm, report_repo, user_id, staff_login):
    rid = new_report(report_repo, user_id)
    assert report_vm.can_undo_report(rid) is False
    assert report_vm.undo() == "Nothing to undo."


def test_status_change_can_be_undone(report_vm, report_repo, user_id, staff_login):
    rid = new_report(report_repo, user_id)
    before = report_repo.get(rid)["status"]
    target = report_vm.allowed_next_statuses(rid)[0]

    assert report_vm.change_status(rid, target) is None
    assert report_repo.get(rid)["status"] == target
    assert report_vm.can_undo_report(rid) is True

    assert report_vm.undo() is None
    assert report_repo.get(rid)["status"] == before
    assert report_vm.can_undo_report(rid) is False

    actions = [a["action"] for a in report_repo.list_actions(rid)]
    assert actions[-1] == "undo"


def test_undo_only_offered_for_the_report_that_changed(
    report_vm, report_repo, user_id, staff_login
):
    first = new_report(report_repo, user_id, "2026-12-01 08:00")
    second = new_report(report_repo, user_id, "2026-12-02 08:00")
    target = report_vm.allowed_next_statuses(first)[0]

    report_vm.change_status(first, target)
    assert report_vm.can_undo_report(first) is True
    assert report_vm.can_undo_report(second) is False


def test_logout_clears_undo_history(
    report_vm, report_repo, user_id, staff_login, auth_vm
):
    rid = new_report(report_repo, user_id)
    report_vm.change_status(rid, report_vm.allowed_next_statuses(rid)[0])
    auth_vm.logout()
    assert report_vm.can_undo_report(rid) is False


def test_status_change_and_undo_notify_subscribers(
    report_vm, report_repo, user_id, staff_login
):
    rid = new_report(report_repo, user_id)
    calls = []
    report_vm.subscribe(lambda: calls.append("hit"))
    target = report_vm.allowed_next_statuses(rid)[0]

    report_vm.change_status(rid, target)
    after_change = len(calls)
    assert after_change >= 1

    report_vm.undo()
    assert len(calls) > after_change