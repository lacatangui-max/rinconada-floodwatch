"""First-run screen: creates the first administrator account."""

import flet as ft

from theme import BODY_FONT, HEADING_FONT, LOGO_BLUE, RADIUS_PILL, TILE_BG
from views.components import auth_field, auth_label, build_auth_page, build_logo

FIELD_HEIGHT = 52

INTRO = (
    "Welcome! No administrator exists yet. Create the first administrator "
    "account. It can promote staff and manage users."
)


def _label(value: str) -> ft.Control:
    return ft.Container(content=auth_label(value), padding=ft.Padding.only(left=12))


def build_first_admin_view(auth_vm, on_done) -> ft.Control:
    """Return the first-run admin setup screen.

    on_done is called after the administrator has been created.
    """
    full_name = auth_field("e.g. Juan Dela Cruz")
    contact = auth_field("name@email.com or 09XX XXX XXXX")
    password = auth_field("At least 8 characters", password=True)
    confirm = auth_field("Type the password again", password=True)
    full_name.autofocus = True

    fields = {
        "full_name": full_name,
        "username": contact,
        "password": password,
        "confirm_password": confirm,
    }
    labels = {
        "full_name": "Full Name",
        "username": "Phone Number / Email",
        "password": "Password",
        "confirm_password": "Confirm Password",
    }
    for field in fields.values():
        field.height = FIELD_HEIGHT

    message = ft.Text(
        "",
        font_family=BODY_FONT,
        color=ft.Colors.ERROR,
        text_align=ft.TextAlign.CENTER,
    )

    def mark(key, bad):
        fields[key].border_color = ft.Colors.ERROR if bad else ft.Colors.TRANSPARENT

    def handle_create(e):
        for key in fields:
            mark(key, False)
        message.value = ""

        errors = auth_vm.create_first_admin(
            contact.value, password.value, confirm.value, full_name.value
        )
        if not errors:
            on_done()
            return

        problems = []
        for key, text in errors.items():
            if key in fields:
                mark(key, True)
                problems.append(f"{labels[key]}: {text}")
            else:
                problems.append(text)
        message.value = "\n".join(problems)
        e.page.update()

    confirm.on_submit = handle_create

    form = ft.Column(
        controls=[
            ft.Container(height=8),
            build_logo(),
            ft.Container(height=8),
            ft.Text(
                INTRO,
                font_family=BODY_FONT,
                size=14,
                text_align=ft.TextAlign.CENTER,
            ),
            ft.Container(height=4),
            _label("Full Name:"),
            full_name,
            _label("Phone Number / Email:"),
            contact,
            _label("Password:"),
            password,
            _label("Confirm Password:"),
            confirm,
            message,
            ft.Row(
                controls=[
                    ft.FilledButton(
                        "CREATE ADMIN",
                        on_click=handle_create,
                        style=ft.ButtonStyle(
                            bgcolor=TILE_BG,
                            color=LOGO_BLUE,
                            shape=ft.RoundedRectangleBorder(radius=RADIUS_PILL),
                            padding=ft.Padding.symmetric(horizontal=36, vertical=18),
                            text_style=ft.TextStyle(font_family=HEADING_FONT, size=22),
                        ),
                    )
                ],
                alignment=ft.MainAxisAlignment.CENTER,
            ),
            ft.Container(height=8),
        ],
        spacing=6,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
    )

    return build_auth_page(form)