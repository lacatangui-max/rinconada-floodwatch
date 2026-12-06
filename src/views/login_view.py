"""Login view: draws the form and forwards the action to AuthViewModel."""

import logging

import flet as ft

from theme import (
    BODY_FONT,
    HEADING_FONT,
    LINK_BLUE,
    RADIUS_PILL,
    SPLASH_BTN,
    SPLASH_NAVY,
)
from views.components import (
    auth_field,
    auth_label,
    build_auth_page,
    build_logo,
)

logger = logging.getLogger(__name__)


def build_login_view(auth_vm, on_success, on_register) -> ft.Control:
    """Return the login screen. on_success and on_register switch screens."""

    contact = auth_field("name@email.com or 09XX XXX XXXX")
    password = auth_field("Password", password=True)
    contact.autofocus = True  # the cursor starts in the first field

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

    # Pressing Enter in the password field signs the user in.
    password.on_submit = handle_sign_in

    form = ft.Column(
        controls=[
            ft.Container(height=8),
            build_logo(text_color=SPLASH_NAVY),
            ft.Container(height=12),
            ft.Text(
                "WELCOME BACK!",
                font_family=HEADING_FONT,
                size=28,
                color=SPLASH_NAVY,
                text_align=ft.TextAlign.CENTER,
            ),
            auth_label("Email address / phone number:"),
            contact,
            auth_label("Password:"),
            password,
            message,
            ft.Row(
                controls=[
                    ft.FilledButton(
                        "SIGN IN",
                        on_click=handle_sign_in,
                        style=ft.ButtonStyle(
                            bgcolor=SPLASH_BTN,
                            color=ft.Colors.WHITE,
                            shape=ft.RoundedRectangleBorder(radius=RADIUS_PILL),
                            padding=ft.Padding.symmetric(horizontal=48, vertical=16),
                            text_style=ft.TextStyle(font_family=HEADING_FONT, size=20),
                            elevation=6,
                            shadow_color=ft.Colors.with_opacity(0.4, SPLASH_BTN),
                        ),
                    ),
                    busy,
                ],
                alignment=ft.MainAxisAlignment.CENTER,
            ),
            ft.Text(
                "Forgot your password? Ask your barangay staff or an administrator.",
                font_family=BODY_FONT,
                size=12,
                color=ft.Colors.with_opacity(0.7, SPLASH_NAVY),
                text_align=ft.TextAlign.CENTER,
            ),
            ft.Row(
                controls=[
                    ft.Text(
                        "Don't have an account yet?",
                        font_family=BODY_FONT,
                        size=14,
                        color=SPLASH_NAVY,
                    ),
                    # A plain link: no grey pill, aligned with the text beside it.
                    ft.TextButton(
                        "SIGN UP",
                        on_click=lambda e: on_register(),
                        style=ft.ButtonStyle(
                            color=LINK_BLUE,
                            bgcolor=ft.Colors.TRANSPARENT,
                            overlay_color=ft.Colors.TRANSPARENT,
                            padding=ft.Padding.symmetric(horizontal=4, vertical=0),
                            text_style=ft.TextStyle(
                                font_family=BODY_FONT,
                                size=14,
                                weight=ft.FontWeight.BOLD,
                            ),
                        ),
                    ),
                ],
                alignment=ft.MainAxisAlignment.CENTER,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=2,
            ),
            ft.Container(height=8),
        ],
        spacing=10,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
    )

    return build_auth_page(form)