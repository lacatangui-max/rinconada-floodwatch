"""Extra tests for ReportViewModel permissions, history, undo and DB errors."""

import sqlite3

from viewmodels.report_viewmodel import LOGIN_MESSAGE, SAVE_ERROR, STAFF_ONLY


def login_as(auth_vm, make_user, name, role):
    password = make_user(name, role)
    assert auth_vm.login(name, password) is None
    return auth_vm.current_user["id"]


def new_report(report_vm, user_id):
    return report_vm._repo.add(
        user_id,
        "Spot",
        13.4,
        123.4,
        "2020-01-01 08:00",
        "knee",
        "Water on the road",
    )


def boom(*args, **kwargs):
    raise sqlite3.Error("simulated failure")


def skip_validation(monkeypatch):
    monkeypatch.setattr(
        "viewmodels.report_viewmodel.validate_report", lambda *a, **k: {}
    )


EDIT_ARGS = ("Spot", 13.4, 123.4, "knee", "Water on the road", "2020-01-01 08:00")


# ---- reading ----


def test_reports_database_error_returns_empty(report_vm, monkeypatch):
    monkeypatch.setattr(report_vm._repo, "search", boom)
    assert report_vm.reports == []


def test_history_lists_review_actions(report_vm, auth_vm, make_user):
    uid = login_as(auth_vm, make_user, "staff1", "staff")
    rid = new_report(report_vm, uid)
    assert report_vm.history(rid) == []
    assert report_vm.change_status(rid, "under_review") is None
    assert len(report_vm.history(rid)) == 1


# ---- submit ----


def test_submit_requires_login(report_vm):
    errors = report_vm.submit_report(*EDIT_ARGS[:3], "knee", "Water", "2020-01-01")
    assert errors == {"_form": LOGIN_MESSAGE}


def test_submit_database_error(report_vm, auth_vm, make_user, monkeypatch):
    login_as(auth_vm, make_user, "res1", "resident")
    skip_validation(monkeypatch)
    monkeypatch.setattr(report_vm._repo, "add", boom)
    errors = report_vm.submit_report("Spot", 13.4, 123.4, "knee", "Water", "x")
    assert errors == {"_form": SAVE_ERROR}


# ---- edit ----


def test_edit_missing_report(report_vm, auth_vm, make_user):
    login_as(auth_vm, make_user, "res1", "resident")
    assert "_form" in report_vm.edit_report(999, *EDIT_ARGS)


def test_edit_by_other_resident_refused(report_vm, auth_vm, make_user):
    owner = login_as(auth_vm, make_user, "res1", "resident")
    rid = new_report(report_vm, owner)
    auth_vm.logout()
    login_as(auth_vm, make_user, "res2", "resident")
    errors = report_vm.edit_report(rid, *EDIT_ARGS)
    assert errors == {"_form": "You can only edit your own reports."}


def test_edit_when_logged_out_refused(report_vm, auth_vm, make_user):
    owner = login_as(auth_vm, make_user, "res1", "resident")
    rid = new_report(report_vm, owner)
    auth_vm.logout()
    assert "_form" in report_vm.edit_report(rid, *EDIT_ARGS)


def test_edit_validation_errors_are_returned(report_vm, auth_vm, make_user):
    owner = login_as(auth_vm, make_user, "res1", "resident")
    rid = new_report(report_vm, owner)
    errors = report_vm.edit_report(
        rid, "", 999, 999, "knee", "x", "2020-01-01 08:00"
    )
    assert errors


def test_edit_database_error(report_vm, auth_vm, make_user, monkeypatch):
    owner = login_as(auth_vm, make_user, "res1", "resident")
    rid = new_report(report_vm, owner)
    skip_validation(monkeypatch)
    monkeypatch.setattr(report_vm._repo, "update", boom)
    assert report_vm.edit_report(rid, *EDIT_ARGS) == {"_form": SAVE_ERROR}


# ---- delete ----


def test_delete_missing_report(report_vm, auth_vm, make_user):
    login_as(auth_vm, make_user, "res1", "resident")
    assert report_vm.delete_report(999) == "That report no longer exists."


def test_delete_other_residents_report_refused(report_vm, auth_vm, make_user):
    owner = login_as(auth_vm, make_user, "res1", "resident")
    rid = new_report(report_vm, owner)
    auth_vm.logout()
    login_as(auth_vm, make_user, "res2", "resident")
    assert report_vm.delete_report(rid) == "You can only delete your own reports."


def test_delete_database_error(report_vm, auth_vm, make_user, monkeypatch):
    owner = login_as(auth_vm, make_user, "res1", "resident")
    rid = new_report(report_vm, owner)
    monkeypatch.setattr(report_vm._repo, "set_deleted", boom)
    assert report_vm.delete_report(rid) == SAVE_ERROR
    assert report_vm.can_undo is False


# ---- change_status ----


def test_change_status_refused_for_resident(report_vm, auth_vm, make_user):
    owner = login_as(auth_vm, make_user, "res1", "resident")
    rid = new_report(report_vm, owner)
    assert report_vm.change_status(rid, "under_review") == STAFF_ONLY


def test_change_status_missing_report(report_vm, auth_vm, make_user):
    login_as(auth_vm, make_user, "staff1", "staff")
    assert report_vm.change_status(999, "under_review") == (
        "That report no longer exists."
    )


def test_change_status_invalid_transition(report_vm, auth_vm, make_user):
    uid = login_as(auth_vm, make_user, "staff1", "staff")
    rid = new_report(report_vm, uid)
    message = report_vm.change_status(rid, "archived")
    assert message == "A submitted report cannot become archived."


def test_change_status_database_error(report_vm, auth_vm, make_user, monkeypatch):
    uid = login_as(auth_vm, make_user, "staff1", "staff")
    rid = new_report(report_vm, uid)
    monkeypatch.setattr(report_vm._repo, "update_status", boom)
    assert report_vm.change_status(rid, "under_review") == SAVE_ERROR


# ---- undo ----


def test_undo_with_nothing_to_undo(report_vm):
    assert report_vm.undo() == "Nothing to undo."


def test_undo_restores_previous_status(report_vm, auth_vm, make_user):
    uid = login_as(auth_vm, make_user, "staff1", "staff")
    rid = new_report(report_vm, uid)
    report_vm.change_status(rid, "under_review")
    assert report_vm.undo() is None
    assert report_vm._repo.get(rid)["status"] == "submitted"


def test_undo_restores_deleted_report(report_vm, auth_vm, make_user):
    owner = login_as(auth_vm, make_user, "res1", "resident")
    rid = new_report(report_vm, owner)
    assert report_vm.delete_report(rid) is None
    assert report_vm.undo() is None
    assert report_vm._repo.get(rid)["is_deleted"] == 0


def test_undo_database_error(report_vm, auth_vm, make_user, monkeypatch):
    owner = login_as(auth_vm, make_user, "res1", "resident")
    rid = new_report(report_vm, owner)
    report_vm.delete_report(rid)
    monkeypatch.setattr(report_vm._repo, "set_deleted", boom)
    assert report_vm.undo() == SAVE_ERROR