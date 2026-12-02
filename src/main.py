import flet as ft

from app_info import APP_NAME, APP_VERSION


def main(page: ft.Page):
    page.title = APP_NAME
    page.add(ft.Text(f"{APP_NAME} v{APP_VERSION}"))


if __name__ == "__main__":
    ft.run(main)