"""Greeting view: shown after sign-in, before the main app."""

import flet as ft

from theme import (
    HEADING_FONT,
    LOGO_BLUE,
    MAX_CONTENT_WIDTH,
    RADIUS_PILL,
    SERIF_FONT,
    TILE_BG,
    page_gradient,
)
from views.components import build_logo


def build_greeting_view(first_name: str, on_start) -> ft.Control:
    """Return the 'Hi, <name>' screen. on_start opens the main app."""

    start_button = ft.FilledButton(
        "START",
        on_click=lambda e: on_start(),
        width=300,
        height=44,
        style=ft.ButtonStyle(
            bgcolor=TILE_BG,
            color=LOGO_BLUE,
            shape=ft.RoundedRectangleBorder(radius=RADIUS_PILL),
            text_style=ft.TextStyle(font_family=HEADING_FONT, size=20),
        ),
    )

    return ft.Container(
        expand=True,
        gradient=page_gradient(),
        padding=24,
        alignment=ft.Alignment(0, -1),
        content=ft.Column(
            controls=[
                ft.Container(height=32),
                build_logo(),
                ft.Container(expand=True),
                ft.Text(
                    f"Hi, {first_name}",
                    font_family=SERIF_FONT,
                    size=44,
                    color=ft.Colors.BLACK,
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Text(
                    "Welcome to Rinconada Flood Watch!",
                    font_family=SERIF_FONT,
                    size=17,
                    color=ft.Colors.BLACK_54,
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Container(height=48),
                ft.Row(
                    controls=[start_button],
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
                ft.Container(expand=True),
                ft.Container(expand=True),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            width=MAX_CONTENT_WIDTH,
        ),
    )