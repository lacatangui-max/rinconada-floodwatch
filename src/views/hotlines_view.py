"""Hotlines view: emergency numbers for Rinconada and nearby areas."""

import flet as ft

from data.hotlines import HOTLINES
from theme import (
    BODY_FONT,
    CARD,
    HEADING_FONT,
    LOGO_RED,
    RADIUS_CARD,
    SPLASH_NAVY,
)


def build_hotlines_view(on_back) -> ft.Control:
    """Return the Hotlines screen. on_back returns to the dashboard."""

    rows: list[ft.Control] = []
    for agency, lines in HOTLINES:
        rows.append(
            ft.Text(
                agency,
                font_family=BODY_FONT,
                size=14,
                weight=ft.FontWeight.BOLD,
                color=ft.Colors.BLACK,
                text_align=ft.TextAlign.CENTER,
            )
        )
        for line in lines:
            rows.append(
                ft.Text(
                    f"\u2022  {line}",
                    font_family=BODY_FONT,
                    size=13,
                    color=ft.Colors.BLACK,
                    text_align=ft.TextAlign.CENTER,
                )
            )

    card = ft.Container(
        padding=ft.Padding.symmetric(horizontal=20, vertical=24),
        bgcolor=CARD,
        border_radius=RADIUS_CARD,
        shadow=ft.BoxShadow(
            blur_radius=16,
            color=ft.Colors.with_opacity(0.25, SPLASH_NAVY),
            offset=ft.Offset(0, 6),
        ),
        content=ft.Column(
            controls=rows,
            spacing=6,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )

    return ft.Column(
        controls=[
            ft.Row(
                controls=[
                    ft.IconButton(
                        icon=ft.Icons.ARROW_BACK,
                        icon_color=SPLASH_NAVY,
                        tooltip="Back",
                        on_click=on_back,
                    )
                ]
            ),
            ft.Text(
                "EMERGENCY HOTLINES",
                font_family=HEADING_FONT,
                size=30,
                color=LOGO_RED,
                text_align=ft.TextAlign.CENTER,
            ),
            ft.Container(height=8),
            card,
            ft.Container(height=16),
        ],
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )