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
    assert user_repo.username_exists("nobody") is False\

def test_get_by_id(user_repo, user_id):
    assert user_repo.get(user_id)["username"] == "juan_test"


def test_list_all_is_sorted_by_username(user_repo):
    user_repo.add("zed_test", "hash", "salt")
    user_repo.add("amy_test", "hash", "salt")
    names = [row["username"] for row in user_repo.list_all()]
    assert names == sorted(names)