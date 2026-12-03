"""Tests for AuthViewModel.change_password and logout."""

from viewmodels.auth_viewmodel import DB_ERROR


def login_as(auth_vm, make_user, name, role="resident"):
    password = make_user(name, role)
    assert auth_vm.login(name, password) is None
    return password


def test_change_password_requires_login(auth_vm):
    result = auth_vm.change_password("old", "newpassword1", "newpassword1")
    assert result == "You must be logged in to change your password."


def test_change_password_wrong_current(auth_vm, make_user):
    login_as(auth_vm, make_user, "maria")
    result = auth_vm.change_password("wrong", "newpassword1", "newpassword1")
    assert result == "Your current password is incorrect."


def test_change_password_too_short(auth_vm, make_user):
    old = login_as(auth_vm, make_user, "maria")
    result = auth_vm.change_password(old, "short", "short")
    assert result == "Your new password must be at least 8 characters."


def test_change_password_mismatch(auth_vm, make_user):
    old = login_as(auth_vm, make_user, "maria")
    result = auth_vm.change_password(old, "newpassword1", "different123")
    assert result == "The new passwords do not match."


def test_change_password_success_updates_login(auth_vm, make_user):
    old = login_as(auth_vm, make_user, "maria")
    assert auth_vm.change_password(old, "newpassword1", "newpassword1") is None
    auth_vm.logout()
    assert auth_vm.login("maria", old) is not None
    assert auth_vm.login("maria", "newpassword1") is None


def test_change_password_keeps_user_logged_in(auth_vm, make_user):
    old = login_as(auth_vm, make_user, "maria")
    auth_vm.change_password(old, "newpassword1", "newpassword1")
    assert auth_vm.current_user["username"] == "maria"


def test_change_password_database_error(auth_vm, make_user, monkeypatch):
    import sqlite3

    old = login_as(auth_vm, make_user, "maria")

    def boom(*args, **kwargs):
        raise sqlite3.Error("simulated failure")

    monkeypatch.setattr(auth_vm._users, "update_password", boom)
    result = auth_vm.change_password(old, "newpassword1", "newpassword1")
    assert result == DB_ERROR


def test_logout_clears_user_and_notifies(auth_vm, make_user):
    login_as(auth_vm, make_user, "maria")
    calls = []
    auth_vm.subscribe(lambda: calls.append(1))
    auth_vm.logout()
    assert auth_vm.current_user is None
    assert calls == [1]