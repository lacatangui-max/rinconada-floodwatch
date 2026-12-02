import pytest

from data.database import connect, init_db
from data.report_repository import ReportRepository
from data.user_repository import UserRepository
from viewmodels.auth_viewmodel import AuthViewModel
from viewmodels.report_viewmodel import ReportViewModel
from viewmodels.security import hash_password


@pytest.fixture
def conn(tmp_path):
    """A fresh temporary database for each test."""
    connection = connect(tmp_path / "test.db")
    init_db(connection)
    yield connection
    connection.close()


@pytest.fixture
def user_repo(conn):
    return UserRepository(conn)


@pytest.fixture
def report_repo(conn):
    return ReportRepository(conn)


@pytest.fixture
def user_id(user_repo):
    """A resident user that reports can belong to."""
    return user_repo.add("juan_test", "fakehash", "fakesalt", "resident")


@pytest.fixture
def auth_vm(user_repo):
    return AuthViewModel(user_repo)


@pytest.fixture
def report_vm(report_repo, auth_vm):
    return ReportViewModel(report_repo, auth_vm)


@pytest.fixture
def make_user(user_repo):
    """Create a real account and return its password."""

    def _make(username, role="resident", password="password123"):
        salt, digest = hash_password(password)
        user_repo.add(username, digest, salt, role)
        return password

    return _make