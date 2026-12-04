"""Splash view: the first screen shown when the app starts."""

import flet as ft

from theme import (
    BTN_PRIMARY,
    LOGO_FONT,
    MAX_CONTENT_WIDTH,
    RADIUS_PILL,
    splash_gradient,
)
from views.components import build_welcome_logo


def build_splash_view(on_start) -> ft.Control:
    """Return the welcome screen. on_start moves on to the login screen."""

    start_button = ft.FilledButton(
        "Start Now",
        on_click=lambda e: on_start(),
        width=320,
        height=52,
        style=ft.ButtonStyle(
            bgcolor=BTN_PRIMARY,
            color=ft.Colors.WHITE,
            shape=ft.RoundedRectangleBorder(radius=RADIUS_PILL),
            text_style=ft.TextStyle(font_family=LOGO_FONT, size=22),
        ),
    )

    return ft.Container(
        expand=True,
        gradient=splash_gradient(),
        padding=24,
        alignment=ft.Alignment(0, 0),
        content=ft.Column(
            controls=[
                ft.Container(expand=True),  # pushes the logo to the middle
                build_welcome_logo(size=44),
                ft.Container(expand=True),  # pushes the button to the bottom
                ft.Row(
                    controls=[start_button],
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
                ft.Container(height=24),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            width=MAX_CONTENT_WIDTH,
        ),
    )