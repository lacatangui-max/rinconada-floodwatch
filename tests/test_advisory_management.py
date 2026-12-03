"""Tests for editing, hiding and listing advisories."""

import pytest

from constants import ALL_MUNICIPALITIES
from data.advisory_repository import AdvisoryRepository
from viewmodels.advisory_viewmodel import AdvisoryViewModel


def login_as(auth_vm, make_user, name, role):
    password = make_user(name, role)
    assert auth_vm.login(name, password) is None
    return auth_vm.current_user["id"]


@pytest.fixture
def repo(conn):
    return AdvisoryRepository(conn)


@pytest.fixture
def vm(repo, auth_vm):
    return AdvisoryViewModel(repo, auth_vm)


# ---- Repository ----


def test_repo_get_returns_saved_advisory(repo, auth_vm, make_user):
    uid = login_as(auth_vm, make_user, "staff1", "staff")
    new_id = repo.add("Heavy rain", "Stay alert.", "Nabua", uid)
    row = repo.get(new_id)
    assert row["title"] == "Heavy rain"
    assert row["is_active"] == 1


def test_repo_get_missing_returns_none(repo):
    assert repo.get(999) is None


def test_repo_list_all_includes_hidden_newest_first(repo, auth_vm, make_user):
    uid = login_as(auth_vm, make_user, "staff1", "staff")
    first = repo.add("First", "1", "Nabua", uid)
    repo.add("Second", "2", "Nabua", uid)
    repo.deactivate(first)
    assert [r["title"] for r in repo.list_all()] == ["Second", "First"]


def test_repo_list_active_for_filters_and_includes_all(repo, auth_vm, make_user):
    uid = login_as(auth_vm, make_user, "staff1", "staff")
    repo.add("Nabua only", "n", "Nabua", uid)
    repo.add("Baao only", "b", "Baao", uid)
    repo.add("Everyone", "e", ALL_MUNICIPALITIES, uid)
    titles = [r["title"] for r in repo.list_active_for("Nabua")]
    assert titles == ["Everyone", "Nabua only"]


def test_repo_update_changes_fields(repo, auth_vm, make_user):
    uid = login_as(auth_vm, make_user, "staff1", "staff")
    new_id = repo.add("Old", "old", "Nabua", uid)
    assert repo.update(new_id, "New", "new", "Baao") is True
    row = repo.get(new_id)
    assert (row["title"], row["message"], row["municipality"]) == (
        "New",
        "new",
        "Baao",
    )


def test_repo_update_missing_returns_false(repo):
    assert repo.update(999, "x", "y", "Nabua") is False


def test_repo_activate_restores_advisory(repo, auth_vm, make_user):
    uid = login_as(auth_vm, make_user, "staff1", "staff")
    new_id = repo.add("A", "a", "Nabua", uid)
    repo.deactivate(new_id)
    repo.activate(new_id)
    assert repo.get(new_id)["is_active"] == 1


# ---- ViewModel ----


def test_vm_edit_by_staff_succeeds(vm, repo, auth_vm, make_user):
    login_as(auth_vm, make_user, "staff1", "staff")
    assert vm.post("Old", "old", "Nabua") == {}
    advisory_id = repo.list_all()[0]["id"]
    assert vm.edit(advisory_id, "  New  ", "new text", "Baao") == {}
    row = repo.get(advisory_id)
    assert (row["title"], row["municipality"]) == ("New", "Baao")


def test_vm_edit_by_resident_is_refused(vm, repo, auth_vm, make_user):
    login_as(auth_vm, make_user, "staff1", "staff")
    vm.post("Old", "old", "Nabua")
    advisory_id = repo.list_all()[0]["id"]
    auth_vm.logout()
    login_as(auth_vm, make_user, "res1", "resident")
    assert "_form" in vm.edit(advisory_id, "Hack", "hack", "Nabua")
    assert repo.get(advisory_id)["title"] == "Old"


def test_vm_edit_validates_fields(vm, auth_vm, make_user):
    login_as(auth_vm, make_user, "staff1", "staff")
    errors = vm.edit(1, "", "  ", "Nowhere")
    assert set(errors) == {"title", "message", "municipality"}


def test_vm_edit_missing_advisory_reports_error(vm, auth_vm, make_user):
    login_as(auth_vm, make_user, "staff1", "staff")
    assert "_form" in vm.edit(999, "Title", "Message", "Nabua")


def test_vm_set_active_hides_and_shows(vm, repo, auth_vm, make_user):
    login_as(auth_vm, make_user, "staff1", "staff")
    vm.post("A", "a", "Nabua")
    advisory_id = repo.list_all()[0]["id"]
    assert vm.set_active(advisory_id, False) is None
    assert vm.live_count == 0
    assert vm.set_active(advisory_id, True) is None
    assert vm.live_count == 1


def test_vm_set_active_refused_for_resident(vm, auth_vm, make_user):
    login_as(auth_vm, make_user, "res1", "resident")
    assert vm.set_active(1, False) is not None


def test_vm_all_advisories_staff_only(vm, auth_vm, make_user):
    login_as(auth_vm, make_user, "staff1", "staff")
    vm.post("A", "a", "Nabua")
    assert len(vm.all_advisories()) == 1
    auth_vm.logout()
    login_as(auth_vm, make_user, "res1", "resident")
    assert vm.all_advisories() == []


def test_vm_advisories_for_residents_hides_inactive(vm, repo, auth_vm, make_user):
    login_as(auth_vm, make_user, "staff1", "staff")
    vm.post("Visible", "v", "Nabua")
    vm.post("Hidden", "h", "Nabua")
    hidden_id = repo.list_all()[0]["id"]
    vm.set_active(hidden_id, False)
    assert [r["title"] for r in vm.advisories_for("Nabua")] == ["Visible"]