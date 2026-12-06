"""Tests for the first-run administrator setup."""

from viewmodels.auth_viewmodel import ADMIN_EXISTS

PASSWORD = "password123"


def test_has_admin_is_false_on_fresh_database(user_repo):
    assert user_repo.has_admin() is False


def test_has_admin_ignores_non_admin_roles(make_user, user_repo):
    make_user("resident@example.com", role="resident")
    make_user("staff@example.com", role="staff")
    assert user_repo.has_admin() is False


def test_has_admin_is_true_once_an_admin_exists(make_user, user_repo):
    make_user("admin@example.com", role="admin")
    assert user_repo.has_admin() is True


def test_fresh_database_needs_first_admin(auth_vm):
    assert auth_vm.needs_first_admin() is True


def test_create_first_admin_succeeds_and_can_log_in(auth_vm):
    errors = auth_vm.create_first_admin(
        "admin@example.com", PASSWORD, PASSWORD, "Test Admin"
    )
    assert errors == {}
    assert auth_vm.needs_first_admin() is False
    assert auth_vm.login("admin@example.com", PASSWORD) is None
    assert auth_vm.current_user["role"] == "admin"
    assert auth_vm.current_user["full_name"] == "Test Admin"


def test_second_admin_is_blocked(auth_vm):
    auth_vm.create_first_admin("admin@example.com", PASSWORD, PASSWORD, "Test Admin")
    errors = auth_vm.create_first_admin(
        "other@example.com", PASSWORD, PASSWORD, "Other Admin"
    )
    assert errors == {"_form": ADMIN_EXISTS}


def test_blocked_when_admin_was_created_another_way(make_user, auth_vm):
    make_user("existing@example.com", role="admin")
    errors = auth_vm.create_first_admin(
        "new@example.com", PASSWORD, PASSWORD, "New Admin"
    )
    assert errors == {"_form": ADMIN_EXISTS}


def test_password_mismatch_is_rejected(auth_vm):
    errors = auth_vm.create_first_admin(
        "admin@example.com", PASSWORD, "different123", "Test Admin"
    )
    assert "confirm_password" in errors
    assert auth_vm.needs_first_admin() is True


def test_blank_name_and_bad_contact_are_rejected(auth_vm):
    errors = auth_vm.create_first_admin("not-a-contact", PASSWORD, PASSWORD, "")
    assert "full_name" in errors
    assert "username" in errors
    assert auth_vm.needs_first_admin() is True


def test_taken_username_is_rejected(make_user, auth_vm):
    make_user("taken@example.com", role="resident")
    errors = auth_vm.create_first_admin(
        "taken@example.com", PASSWORD, PASSWORD, "Test Admin"
    )
    assert "username" in errors
    assert auth_vm.needs_first_admin() is True