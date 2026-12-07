import sqlite3

from viewmodels.auth_viewmodel import DB_ERROR, INACTIVE


def test_register_then_login(auth_vm):
    assert auth_vm.register("juan_test", "password123") == {}
    assert auth_vm.login("juan_test", "password123") is None
    assert auth_vm.is_logged_in
    assert auth_vm.current_user["role"] == "resident"


def test_password_is_stored_hashed(auth_vm, user_repo):
    auth_vm.register("juan_test", "password123")
    stored = user_repo.get_by_username("juan_test")
    assert stored["password_hash"] != "password123"


def test_duplicate_username_is_refused(auth_vm):
    auth_vm.register("juan_test", "password123")
    errors = auth_vm.register("juan_test", "otherpass123")
    assert "username" in errors


def test_short_password_is_refused(auth_vm):
    assert "password" in auth_vm.register("juan_test", "short")


def test_wrong_password_is_refused(auth_vm):
    auth_vm.register("juan_test", "password123")
    assert auth_vm.login("juan_test", "wrong-pass") is not None
    assert not auth_vm.is_logged_in


def test_unknown_user_gets_the_same_message(auth_vm):
    auth_vm.register("juan_test", "password123")
    unknown = auth_vm.login("nobody_here", "password123")
    wrong = auth_vm.login("juan_test", "wrong-pass")
    assert unknown == wrong


def test_logout_clears_user(auth_vm):
    auth_vm.register("juan_test", "password123")
    auth_vm.login("juan_test", "password123")
    auth_vm.logout()
    assert auth_vm.current_user is None


def test_login_notifies_subscribers(auth_vm):
    calls = []
    auth_vm.subscribe(lambda: calls.append(1))
    auth_vm.register("juan_test", "password123")
    auth_vm.login("juan_test", "password123")
    assert calls == [1]

def test_register_database_error(auth_vm, monkeypatch):
    def boom(*args, **kwargs):
        raise sqlite3.Error("simulated failure")

    monkeypatch.setattr(auth_vm._users, "username_exists", boom)
    assert auth_vm.register("juan@example.com", "password123") == {
        "_form": DB_ERROR
    }


def test_needs_first_admin_database_error(auth_vm, monkeypatch):
    def boom():
        raise sqlite3.Error("simulated failure")

    monkeypatch.setattr(auth_vm._users, "has_admin", boom)
    assert auth_vm.needs_first_admin() is False


def test_create_first_admin_database_error(auth_vm, monkeypatch):
    def boom(*args, **kwargs):
        raise sqlite3.Error("simulated failure")

    monkeypatch.setattr(auth_vm._users, "has_admin", boom)
    assert auth_vm.create_first_admin(
        "admin@example.com", "password123", "password123", "Test Admin"
    ) == {"_form": DB_ERROR}


def test_login_database_error(auth_vm, monkeypatch):
    def boom(*args, **kwargs):
        raise sqlite3.Error("simulated failure")

    monkeypatch.setattr(auth_vm._users, "get_by_username", boom)
    assert auth_vm.login("juan@example.com", "password123") == DB_ERROR


def test_inactive_account_cannot_login(auth_vm, make_user, user_repo):
    make_user("inactive@example.com")
    user = user_repo.get_by_username("inactive@example.com")
    user_repo.set_active(user["id"], False)

    assert auth_vm.login("inactive@example.com", "password123") == INACTIVE
    assert auth_vm.is_logged_in is False


def test_update_profile_requires_login(auth_vm):
    result = auth_vm.update_profile(
        "juan@example.com", "Juan Test", "Nabua", "San Isidro"
    )
    assert "_form" in result


def test_update_profile_success(auth_vm, make_user):
    make_user("maria@example.com")
    assert auth_vm.login("maria@example.com", "password123") is None

    result = auth_vm.update_profile(
        "maria.new@example.com", "Maria Test", "Nabua", "San Isidro"
    )

    assert result == {}
    assert auth_vm.current_user["username"] == "maria.new@example.com"
    assert auth_vm.current_user["full_name"] == "Maria Test"
    assert auth_vm.current_user["municipality"] == "Nabua"
    assert auth_vm.current_user["barangay"] == "San Isidro"


def test_update_profile_rejects_duplicate_username(auth_vm, make_user):
    make_user("maria@example.com")
    make_user("other@example.com")
    auth_vm.login("maria@example.com", "password123")

    result = auth_vm.update_profile(
        "other@example.com", "Maria Test", "Nabua", "San Isidro"
    )

    assert "username" in result


def test_update_profile_rejects_invalid_contact(auth_vm, make_user):
    make_user("maria@example.com")
    auth_vm.login("maria@example.com", "password123")

    result = auth_vm.update_profile(
        "invalid-contact", "Maria Test", "Nabua", "San Isidro"
    )

    assert "username" in result


def test_update_profile_rejects_invalid_fields(auth_vm, make_user):
    make_user("maria@example.com")
    auth_vm.login("maria@example.com", "password123")

    result = auth_vm.update_profile(
        "maria@example.com", "", "Invalid Municipality", "New Barangay"
    )

    assert "full_name" in result
    assert "municipality" in result
    assert "barangay" not in result


def test_update_profile_database_error(auth_vm, make_user, monkeypatch):
    make_user("maria@example.com")
    auth_vm.login("maria@example.com", "password123")

    def boom(*args, **kwargs):
        raise sqlite3.Error("simulated failure")

    monkeypatch.setattr(auth_vm._users, "update_profile", boom)

    result = auth_vm.update_profile(
        "maria@example.com", "Maria Test", "Nabua", "San Isidro"
    )

    assert result == {"_form": DB_ERROR}
