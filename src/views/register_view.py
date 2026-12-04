"""Register view: draws the sign-up form and forwards it to AuthViewModel."""

import flet as ft

from constants import MUNICIPALITIES
from theme import (
    BODY_FONT,
    HEADING_FONT,
    INPUT_AUTH,
    LOGO_BLUE,
    RADIUS_PILL,
    TILE_BG,
)
from views.components import (
    auth_field,
    auth_label,
    build_auth_page,
    build_logo,
)

TERMS_LINK_BLUE = "#1A1AA0"
FIELD_HEIGHT = 52

TERMS_TEXT = (
    "Rinconada FloodWatch is a student prototype. Reports shown here are "
    "community observations. They are not official warnings or evacuation "
    "orders. In an emergency, contact your local disaster risk reduction "
    "office. Please use only made-up information while testing the app."
)


def _label(value: str) -> ft.Control:
    """Field label with a small left indent, as in the design."""
    return ft.Container(
        content=auth_label(value),
        padding=ft.Padding.only(left=12),
    )


def build_register_view(auth_vm, on_done, on_back) -> ft.Control:
    """Return the sign-up screen.

    on_done is called after a successful sign-up; on_back returns to login.
    """

    full_name = auth_field("")
    contact = auth_field("")
    barangay = auth_field("")
    password = auth_field("", password=True)

    # The dropdown is transparent and fills a mauve pill container, because
    # Flet's Dropdown ignores bgcolor and sizes itself to its content.
    municipality = ft.Dropdown(
        options=[ft.DropdownOption(key=name, text=name) for name in MUNICIPALITIES],
        text_style=ft.TextStyle(font_family=BODY_FONT),
        filled=False,
        border_color=ft.Colors.TRANSPARENT,
        content_padding=ft.Padding.symmetric(horizontal=16, vertical=0),
        expand=True,
    )
    municipality_box = ft.Container(
        content=ft.Row([municipality]),
        bgcolor=INPUT_AUTH,
        border_radius=RADIUS_PILL,
        height=FIELD_HEIGHT,
    )

    for field in (full_name, contact, barangay, password):
        field.height = FIELD_HEIGHT

    agree = ft.Checkbox(
        value=False,
        shape=ft.RoundedRectangleBorder(radius=6),
        border_side=ft.BorderSide(2, ft.Colors.BLACK),
    )
    message = ft.Text(
        "",
        font_family=BODY_FONT,
        color=ft.Colors.ERROR,
        text_align=ft.TextAlign.CENTER,
    )
    busy = ft.ProgressRing(width=20, height=20, visible=False)

    fields = {
        "full_name": full_name,
        "username": contact,
        "municipality": municipality,
        "barangay": barangay,
        "password": password,
    }

    def show_terms(e):
        dialog = ft.AlertDialog(
            title=ft.Text("Terms and Conditions", font_family=HEADING_FONT),
            content=ft.Text(TERMS_TEXT, font_family=BODY_FONT),
            actions=[
                ft.TextButton("Close", on_click=lambda ev: ev.page.pop_dialog())
            ],
        )
        e.page.show_dialog(dialog)

    def handle_register(e):
        for field in fields.values():
            field.error_text = None
        message.value = ""

        if not agree.value:
            message.value = "Please agree to the Terms and Conditions."
            e.page.update()
            return

        busy.visible = True
        e.page.update()

        profile = {
            "full_name": (full_name.value or "").strip(),
            "municipality": municipality.value,
            "barangay": (barangay.value or "").strip(),
        }
        errors = auth_vm.register(contact.value, password.value, profile)

        busy.visible = False

        if not errors:
            on_done()
            return

        # Show each message under its field; anything else goes below the form.
        leftover = []
        for key, text in errors.items():
            if key in fields:
                fields[key].error_text = text
            else:
                leftover.append(text)
        message.value = " ".join(leftover)
        e.page.update()

    form = ft.Column(
        controls=[
            ft.Container(height=16),
            build_logo(),
            ft.Container(height=24),
            _label("Full Name:"),
            full_name,
            _label("Phone Number / Email:"),
            contact,
            _label("Municipality:"),
            municipality_box,
            _label("Barangay:"),
            barangay,
            _label("Password:"),
            password,
            ft.Container(height=8),
            ft.Row(
                controls=[
                    agree,
                    ft.Text("Agree to", font_family=BODY_FONT, size=14),
                    ft.TextButton(
                        "Terms and Conditions",
                        on_click=show_terms,
                        style=ft.ButtonStyle(
                            color=TERMS_LINK_BLUE,
                            padding=ft.Padding.all(0),
                            text_style=ft.TextStyle(font_family=BODY_FONT, size=14),
                        ),
                    ),
                ],
                alignment=ft.MainAxisAlignment.CENTER,
                spacing=4,
            ),
            message,
            ft.Row(
                controls=[
                    ft.FilledButton(
                        "CREATE ACCOUNT",
                        on_click=handle_register,
                        style=ft.ButtonStyle(
                            bgcolor=TILE_BG,
                            color=LOGO_BLUE,
                            shape=ft.RoundedRectangleBorder(radius=RADIUS_PILL),
                            padding=ft.Padding.symmetric(horizontal=36, vertical=18),
                            text_style=ft.TextStyle(font_family=HEADING_FONT, size=22),
                        ),
                    ),
                    busy,
                ],
                alignment=ft.MainAxisAlignment.CENTER,
            ),
            ft.Row(
                controls=[
                    ft.Text("Already have an account?", font_family=BODY_FONT, size=14),
                    ft.TextButton(
                        "SIGN IN",
                        on_click=on_back,
                        style=ft.ButtonStyle(
                            color=ft.Colors.BLACK,
                            padding=ft.Padding.all(0),
                            text_style=ft.TextStyle(font_family=BODY_FONT, size=14),
                        ),
                    ),
                ],
                alignment=ft.MainAxisAlignment.CENTER,
                spacing=4,
            ),
            ft.Container(height=24),
        ],
        spacing=6,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
    )

    return build_auth_page(form)