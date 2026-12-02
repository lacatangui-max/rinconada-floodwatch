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