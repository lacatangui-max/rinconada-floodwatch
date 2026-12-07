"""Tests for saved preferences."""

import pytest

from constants import MUNICIPALITIES
from data.settings_repository import SettingsRepository
from viewmodels.settings_viewmodel import SettingsViewModel

MUNICIPALITY = next(iter(MUNICIPALITIES))


@pytest.fixture
def settings_repo(conn):
    return SettingsRepository(conn)


@pytest.fixture
def settings_vm(settings_repo, auth_vm):
    return SettingsViewModel(settings_repo, auth_vm)


@pytest.fixture
def login(auth_vm, make_user):
    def _login(username, role="resident"):
        password = make_user(username, role)
        assert auth_vm.login(username, password) is None

    return _login


def test_repository_returns_default_then_saved_value(settings_repo):
    assert settings_repo.get("missing", "fallback") == "fallback"
    settings_repo.set("k", "one")
    settings_repo.set("k", "two")
    assert settings_repo.get("k") == "two"


def test_defaults_when_logged_out(settings_vm):
    assert settings_vm.dark_mode() is False
    assert settings_vm.default_municipality() is None
    assert settings_vm.set_dark_mode(True) is False
    assert settings_vm.set_default_municipality(MUNICIPALITY) is False


def test_dark_mode_defaults_to_light(settings_vm, login):
    login("juan@example.com")
    assert settings_vm.dark_mode() is False


def test_dark_mode_is_saved_and_survives_a_new_viewmodel(
    settings_vm, settings_repo, auth_vm, login
):
    login("juan@example.com")
    assert settings_vm.set_dark_mode(True) is True
    assert settings_vm.dark_mode() is True

    reopened = SettingsViewModel(settings_repo, auth_vm)
    assert reopened.dark_mode() is True

    settings_vm.set_dark_mode(False)
    assert reopened.dark_mode() is False


def test_settings_are_separate_per_user(settings_vm, auth_vm, login):
    login("juan@example.com")
    settings_vm.set_dark_mode(True)
    settings_vm.set_default_municipality(MUNICIPALITY)
    auth_vm.logout()

    login("maria@example.com")
    assert settings_vm.dark_mode() is False
    assert settings_vm.default_municipality() is None


def test_default_municipality_is_saved(settings_vm, login):
    login("juan@example.com")
    assert settings_vm.default_municipality() is None
    assert settings_vm.set_default_municipality(MUNICIPALITY) is True
    assert settings_vm.default_municipality() == MUNICIPALITY


def test_unknown_municipality_is_rejected(settings_vm, login):
    login("juan@example.com")
    assert settings_vm.set_default_municipality("Atlantis") is False
    assert settings_vm.default_municipality() is None