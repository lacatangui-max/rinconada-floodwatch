import pytest

from data.database import connect, init_db
from data.report_repository import ReportRepository
from data.user_repository import UserRepository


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