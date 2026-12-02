import sqlite3

import pytest


def test_add_and_get_by_username(user_repo):
    new_id = user_repo.add("maria_test", "hash", "salt", "staff")
    user = user_repo.get_by_username("maria_test")
    assert user["id"] == new_id
    assert user["role"] == "staff"


def test_duplicate_username_is_rejected(user_repo):
    user_repo.add("same_name", "hash", "salt")
    with pytest.raises(sqlite3.IntegrityError):
        user_repo.add("same_name", "hash2", "salt2")


def test_invalid_role_is_rejected(user_repo):
    with pytest.raises(sqlite3.IntegrityError):
        user_repo.add("odd_role", "hash", "salt", "superhero")


def test_username_exists(user_repo, user_id):
    assert user_repo.username_exists("juan_test") is True
    assert user_repo.username_exists("nobody") is False