"""Tests that AdvisoryViewModel handles database failures gracefully."""

import sqlite3

import pytest

from data.advisory_repository import AdvisoryRepository
from viewmodels.advisory_viewmodel import GENERIC_ERROR, AdvisoryViewModel


def login_as(auth_vm, make_user, name, role):
    password = make_user(name, role)
    assert auth_vm.login(name, password) is None


def boom(*args, **kwargs):
    raise sqlite3.Error("simulated failure")


@pytest.fixture
def repo(conn):
    return AdvisoryRepository(conn)


@pytest.fixture
def vm(repo, auth_vm, make_user):
    login_as(auth_vm, make_user, "staff1", "staff")
    return AdvisoryViewModel(repo, auth_vm)


def test_post_database_error(vm, repo, monkeypatch):
    monkeypatch.setattr(repo, "add", boom)
    assert vm.post("Title", "Message", "Nabua") == {"_form": GENERIC_ERROR}


def test_edit_database_error(vm, repo, monkeypatch):
    monkeypatch.setattr(repo, "update", boom)
    assert vm.edit(1, "Title", "Message", "Nabua") == {"_form": GENERIC_ERROR}


def test_set_active_database_error_on_hide(vm, repo, monkeypatch):
    monkeypatch.setattr(repo, "deactivate", boom)
    assert vm.set_active(1, False) == GENERIC_ERROR


def test_set_active_database_error_on_show(vm, repo, monkeypatch):
    monkeypatch.setattr(repo, "activate", boom)
    assert vm.set_active(1, True) == GENERIC_ERROR


def test_latest_for_database_error_returns_none(vm, repo, monkeypatch):
    monkeypatch.setattr(repo, "latest_for", boom)
    assert vm.latest_for("Nabua") is None


def test_advisories_for_database_error_returns_empty(vm, repo, monkeypatch):
    monkeypatch.setattr(repo, "list_active_for", boom)
    assert vm.advisories_for("Nabua") == []


def test_all_advisories_database_error_returns_empty(vm, repo, monkeypatch):
    monkeypatch.setattr(repo, "list_all", boom)
    assert vm.all_advisories() == []


def test_failed_post_does_not_notify(vm, repo, monkeypatch):
    calls = []
    vm.subscribe(lambda: calls.append(1))
    monkeypatch.setattr(repo, "add", boom)
    vm.post("Title", "Message", "Nabua")
    assert calls == []