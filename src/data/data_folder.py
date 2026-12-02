"""Locate the user data folder where the database and log file live."""

import os
from pathlib import Path

APP_FOLDER = ".rinconada_floodwatch"


def get_data_dir() -> Path:
    """Return the user data folder, creating it if it does not exist."""
    env_dir = os.environ.get("FLET_APP_STORAGE_DATA")
    base = Path(env_dir) if env_dir else Path.home() / APP_FOLDER
    base.mkdir(parents=True, exist_ok=True)
    return base


def get_db_path() -> Path:
    """Return the full path of the SQLite database file."""
    return get_data_dir() / "floodwatch.db"