"""Logging setup: writes errors to a file in the user data folder."""

import logging
import os
from pathlib import Path


def get_log_dir() -> Path:
    """Return the folder where the log file lives, creating it if needed."""
    base = os.getenv("FLET_APP_STORAGE_DATA")
    if base:
        folder = Path(base)
    else:
        folder = Path(os.getenv("APPDATA", str(Path.home()))) / "RinconadaFloodWatch"
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def setup_logging() -> Path:
    """Configure file logging and return the log file path."""
    log_file = get_log_dir() / "floodwatch.log"
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    return log_file