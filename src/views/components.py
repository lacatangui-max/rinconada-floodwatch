"""Small reusable UI pieces that follow the FloodWatch design."""

import flet as ft

from theme import (
    BODY_FONT,
    INPUT_AUTH,
    LOGO_BLUE,
    LOGO_FONT,
    LOGO_RED,
    RADIUS_PILL,
    page_gradient,
)


def logo_text(value: str, size: int, color: str) -> ft.Text:
    """Text in the logo font with the soft drop shadow from the design."""
    return ft.Text(
        value,
        font_family=LOGO_FONT,
        size=size,
        color=color,
        style=ft.TextStyle(
            shadow=ft.BoxShadow(
                blur_radius=4,
                color=ft.Colors.with_opacity(0.35, ft.Colors.BLACK),
                offset=ft.Offset(2, 3),
            )
        ),
    )


def build_logo(size: int = 34) -> ft.Control:
    """Return the 'Rinconada / Flood Watch' wordmark."""
    return ft.Column(
        controls=[
            logo_text("Rinconada", size, LOGO_BLUE),
            ft.Row(
                controls=[
                    logo_text("Flood", int(size * 0.7), ft.Colors.BLACK),
                    logo_text("Watch", int(size * 0.7), LOGO_RED),
                ],
                spacing=6,
                alignment=ft.MainAxisAlignment.CENTER,
            ),
        ],
        spacing=0,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
    )


def build_welcome_logo(size: int = 44) -> ft.Control:
    """Return 'Welcome to' above the wordmark, as on the splash screen."""
    return ft.Column(
        controls=[
            logo_text("Welcome to", int(size * 0.6), ft.Colors.BLACK),
            build_logo(size),
        ],
        spacing=0,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
    )


def auth_label(value: str) -> ft.Text:
    """A field label in the body font."""
    return ft.Text(value, font_family=BODY_FONT, size=15, color=ft.Colors.BLACK)


def auth_field(hint: str, password: bool = False) -> ft.TextField:
    """A rounded mauve input field, as in the login and register designs."""
    return ft.TextField(
        hint_text=hint,
        hint_style=ft.TextStyle(font_family=BODY_FONT),
        text_style=ft.TextStyle(font_family=BODY_FONT),
        password=password,
        can_reveal_password=password,
        filled=True,
        bgcolor=INPUT_AUTH,
        border_radius=RADIUS_PILL,
        border_color=ft.Colors.TRANSPARENT,
        content_padding=16,
    )


def build_auth_page(form: ft.Control) -> ft.Control:
    """Gradient page with the form in a centered, width-limited column.

    On a phone the form fills the width; on a desktop it sits in a narrower
    column in the middle of the window.
    """
    return ft.Container(
        expand=True,
        gradient=page_gradient(),
        padding=24,
        content=ft.Column(
            controls=[
                ft.ResponsiveRow(
                    controls=[
                        ft.Container(
                            content=form,
                            col={"xs": 12, "sm": 10, "md": 6, "lg": 4},
                        )
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                )
            ],
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        ),
    )