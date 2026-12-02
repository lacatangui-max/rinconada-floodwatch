import pytest

from data.database import connect, init_db


@pytest.fixture
def conn(tmp_path):
    """A fresh temporary database for each test."""
    connection = connect(tmp_path / "test.db")
    init_db(connection)
    yield connection
    connection.close()