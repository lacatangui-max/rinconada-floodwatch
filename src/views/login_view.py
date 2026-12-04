"""Login view: draws the form and forwards the action to AuthViewModel."""

import logging

import flet as ft

from theme import (
    BODY_FONT,
    HEADING_FONT,
    INPUT_AUTH,
    LINK_BLUE,
    LOGO_BLUE,
    RADIUS_PILL,
    TILE_BG,
    page_gradient,
)
from views.components import build_logo

logger = logging.getLogger(__name__)


def _label(value: str) -> ft.Text:
    """A field label in the body font."""
    return ft.Text(value, font_family=BODY_FONT, size=15, color=ft.Colors.BLACK)


def _field(hint: str, password: bool = False) -> ft.TextField:
    """Build a rounded input field in the style of the design."""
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


def build_login_view(auth_vm, on_success, on_register) -> ft.Control:
    """Return the login screen. on_success and on_register switch screens."""

    contact = _field("Email or phone number")
    password = _field("Password", password=True)
    message = ft.Text(
        "",
        font_family=BODY_FONT,
        color=ft.Colors.ERROR,
        text_align=ft.TextAlign.CENTER,
    )
    busy = ft.ProgressRing(width=20, height=20, visible=False)

    def handle_sign_in(e):
        message.value = ""
        busy.visible = True
        busy.update()
        message.update()

        error = auth_vm.login(contact.value, password.value)

        busy.visible = False
        busy.update()

        if error is None:
            logger.info("Login succeeded.")
            on_success()
            return

        logger.info("Login failed: %s", error)
        message.value = error
        message.update()

    form = ft.Column(
        controls=[
            ft.Container(height=24),
            build_logo(),
            ft.Container(height=24),
            ft.Text(
                "WELCOME BACK!",
                font_family=HEADING_FONT,
                size=28,
                color=ft.Colors.BLACK54,
                text_align=ft.TextAlign.CENTER,
            ),
            _label("Email address / phone number :"),
            contact,
            _label("Password :"),
            password,
            message,
            ft.Row(
                controls=[
                    ft.FilledButton(
                        "SIGN IN",
                        on_click=handle_sign_in,
                        style=ft.ButtonStyle(
                            bgcolor=TILE_BG,
                            color=LOGO_BLUE,
                            shape=ft.RoundedRectangleBorder(radius=RADIUS_PILL),
                            padding=ft.Padding.symmetric(horizontal=48, vertical=16),
                            text_style=ft.TextStyle(
                                font_family=HEADING_FONT, size=20
                            ),
                        ),
                    ),
                    busy,
                ],
                alignment=ft.MainAxisAlignment.CENTER,
            ),
            ft.Row(
                controls=[
                    ft.Text(
                        "Don't have an account yet?",
                        font_family=BODY_FONT,
                        size=14,
                    ),
                    ft.TextButton(
                        "SIGN UP",
                        on_click=lambda e: on_register(),
                        style=ft.ButtonStyle(
                            color=LINK_BLUE,
                            text_style=ft.TextStyle(
                                font_family=BODY_FONT, size=14
                            ),
                        ),
                    ),
                ],
                alignment=ft.MainAxisAlignment.CENTER,
                spacing=0,
            ),
        ],
        spacing=10,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
    )

    # ResponsiveRow: full width on a phone, a narrower column on a desktop.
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