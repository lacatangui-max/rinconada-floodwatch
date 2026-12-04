
import logging

from data.data_folder import get_data_dir


def setup_logging():
    """Configure application logging in the user data folder."""
    log_file = get_data_dir() / "floodwatch.log"

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(),
        ],
        force=True,
    )

    return log_file
