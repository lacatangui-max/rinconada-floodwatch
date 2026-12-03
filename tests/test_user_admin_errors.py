"""Tests for UserAdminViewModel rules and database-failure handling."""

import sqlite3

import pytest

from viewmodels.user_admin_viewmodel import (
    ADMIN_ONLY,
    DB_ERROR,
    LAST_ADMIN,
    UserAdminViewModel,
)


def login_as(auth_vm, make_user, name, role):
    password = make_user(name, role)
    assert auth_vm.login(name, password) is None


def user_id(user_repo, name):
    return user_repo.get_by_username(name)["id"]


def boom(*args, **kwargs):
    raise sqlite3.Error("simulated failure")


@pytest.fixture
def vm(user_repo, auth_vm):
    return UserAdminViewModel(user_repo, auth_vm)


@pytest.fixture
def admin_setup(vm, auth_vm, make_user, user_repo):
    """Log in as admin1 and create a resident to manage."""
    login_as(auth_vm, make_user, "admin1", "admin")
    make_user("res1", "resident")
    return user_id(user_repo, "res1")


# ---- users list ----


def test_admin_sees_user_list(vm, admin_setup):
    assert len(vm.users) >= 2


def test_resident_gets_empty_user_list(vm, auth_vm, make_user):
    login_as(auth_vm, make_user, "res1", "resident")
    assert vm.users == []


# ---- set_role ----


def test_set_role_refused_for_non_admin(vm, auth_vm, make_user, user_repo):
    login_as(auth_vm, make_user, "staff1", "staff")
    make_user("res1", "resident")
    assert vm.set_role(user_id(user_repo, "res1"), "staff") == ADMIN_ONLY


def test_set_role_unknown_role(vm, admin_setup):
    assert vm.set_role(admin_setup, "superuser") == "Unknown role."


def test_set_role_missing_user(vm, admin_setup):
    assert vm.set_role(9999, "staff") == "That user no longer exists."


def test_set_role_success_and_notifies(vm, admin_setup, user_repo):
    calls = []
    vm.subscribe(lambda: calls.append(1))
    assert vm.set_role(admin_setup, "staff") is None
    assert user_repo.get(admin_setup)["role"] == "staff"
    assert calls == [1]


def test_set_role_blocks_removing_last_admin(
    vm, auth_vm, make_user, user_repo
):
    login_as(auth_vm, make_user, "admin1", "admin")
    make_user("admin2", "admin")
    # Deactivate admin1 in the database so admin2 is the only active admin.
    user_repo.set_active(user_id(user_repo, "admin1"), False)
    assert vm.set_role(user_id(user_repo, "admin2"), "resident") == LAST_ADMIN


def test_set_role_database_error(vm, admin_setup, user_repo, monkeypatch):
    monkeypatch.setattr(user_repo, "set_role", boom)
    assert vm.set_role(admin_setup, "staff") == DB_ERROR


# ---- set_active ----


def test_set_active_refused_for_non_admin(vm, auth_vm, make_user, user_repo):
    login_as(auth_vm, make_user, "staff1", "staff")
    make_user("res1", "resident")
    assert vm.set_active(user_id(user_repo, "res1"), False) == ADMIN_ONLY


def test_set_active_missing_user(vm, admin_setup):
    assert vm.set_active(9999, False) == "That user no longer exists."


def test_set_active_deactivates_user(vm, admin_setup, user_repo):
    assert vm.set_active(admin_setup, False) is None
    assert user_repo.get(admin_setup)["is_active"] == 0


def test_set_active_reactivates_user(vm, admin_setup, user_repo):
    vm.set_active(admin_setup, False)
    assert vm.set_active(admin_setup, True) is None
    assert user_repo.get(admin_setup)["is_active"] == 1


def test_set_active_blocks_deactivating_last_admin(
    vm, auth_vm, make_user, user_repo
):
    login_as(auth_vm, make_user, "admin1", "admin")
    make_user("admin2", "admin")
    user_repo.set_active(user_id(user_repo, "admin1"), False)
    result = vm.set_active(user_id(user_repo, "admin2"), False)
    assert result == LAST_ADMIN


def test_set_active_database_error(vm, admin_setup, user_repo, monkeypatch):
    monkeypatch.setattr(user_repo, "set_active", boom)
    assert vm.set_active(admin_setup, False) == DB_ERROR