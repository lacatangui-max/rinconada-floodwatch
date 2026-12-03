import logging

import flet as ft

from app_info import APP_NAME, APP_VERSION
from logging_setup import setup_logging

logger = logging.getLogger(__name__)


def main(page: ft.Page):
    log_file = setup_logging()
    logger.info("Starting %s v%s (log: %s)", APP_NAME, APP_VERSION, log_file)

    page.title = APP_NAME
    page.add(ft.Text(f"{APP_NAME} v{APP_VERSION}"))


if __name__ == "__main__":
    ft.run(main)