"""Register view: draws the sign-up form and forwards it to AuthViewModel."""

import flet as ft

from constants import BARANGAYS, MUNICIPALITIES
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


def _link_style(color) -> ft.ButtonStyle:
    """A plain text link: no grey pill, no extra padding."""
    return ft.ButtonStyle(
        color=color,
        bgcolor=ft.Colors.TRANSPARENT,
        overlay_color=ft.Colors.TRANSPARENT,
        padding=ft.Padding.symmetric(horizontal=4, vertical=0),
        text_style=ft.TextStyle(
            font_family=BODY_FONT, size=14, weight=ft.FontWeight.BOLD
        ),
    )


def build_register_view(auth_vm, on_done, on_back) -> ft.Control:
    """Return the sign-up screen.

    on_done is called after a successful sign-up; on_back returns to login.
    """

    full_name = auth_field("e.g. Juan Dela Cruz")
    contact = auth_field("name@email.com or 09XX XXX XXXX")
    password = auth_field("At least 8 characters", password=True)
    full_name.autofocus = True  # the cursor starts in the first field

    # The dropdown is transparent and fills a mauve pill container, because
    # Flet's Dropdown ignores bgcolor and sizes itself to its content.
    municipality = ft.Dropdown(
        options=[ft.DropdownOption(key=name, text=name) for name in MUNICIPALITIES],
        hint_text="Choose a municipality",
        hint_style=ft.TextStyle(font_family=BODY_FONT, color="#5A4E4E"),
        text_style=ft.TextStyle(font_family=BODY_FONT, color="#1F1B1B"),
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

    # Barangay works like the Reports form: it stays disabled until a
    # municipality is chosen, then lists only that municipality's barangays.
    barangay = ft.Dropdown(
        options=[],
        hint_text="Choose a municipality first",
        hint_style=ft.TextStyle(font_family=BODY_FONT, color="#5A4E4E"),
        text_style=ft.TextStyle(font_family=BODY_FONT, color="#1F1B1B"),
        filled=False,
        border_color=ft.Colors.TRANSPARENT,
        content_padding=ft.Padding.symmetric(horizontal=16, vertical=0),
        expand=True,
        disabled=True,
    )
    barangay_box = ft.Container(
        content=ft.Row([barangay]),
        bgcolor=INPUT_AUTH,
        border_radius=RADIUS_PILL,
        height=FIELD_HEIGHT,
    )

    def load_barangays(e):
        """Fill the barangay list after a municipality is chosen."""
        names = BARANGAYS.get((municipality.value or "").strip(), [])
        barangay.options = [ft.DropdownOption(key=n, text=n) for n in names]
        barangay.value = None
        barangay.disabled = not names
        barangay.hint_text = (
            "Choose a barangay" if names else "Choose a municipality first"
        )
        municipality.error_text = None
        barangay.error_text = None
        e.page.update()

    # Support both Flet dropdown selection event styles (as in Reports).
    municipality.on_change = load_barangays
    municipality.on_select = load_barangays

    for field in (full_name, contact, password):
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

    labels = {
        "full_name": "Full Name",
        "username": "Phone Number / Email",
        "municipality": "Municipality",
        "barangay": "Barangay",
        "password": "Password",
    }
    boxes = {"municipality": municipality_box, "barangay": barangay_box}

    def mark(key, bad):
        """Outline a field in red when it needs attention.

        Fields have a fixed height, which would hide error_text under them,
        so problems are shown with a red outline and the message above the
        button instead.
        """
        if key in boxes:
            boxes[key].border = ft.Border.all(2, ft.Colors.ERROR) if bad else None
        else:
            fields[key].border_color = (
                ft.Colors.ERROR if bad else ft.Colors.TRANSPARENT
            )

    def handle_register(e):
        for key in fields:
            mark(key, False)
        message.value = ""

        values = {
            "full_name": (full_name.value or "").strip(),
            "username": (contact.value or "").strip(),
            "municipality": municipality.value,
            "barangay": barangay.value,
            "password": password.value,
        }

        # 1. Every detail is required.
        missing = [key for key, value in values.items() if not value]
        if missing:
            for key in missing:
                mark(key, True)
            message.value = (
                "Please fill in all required details before creating your "
                "account.\nMissing: " + ", ".join(labels[key] for key in missing)
            )
            e.page.update()
            return

        # 2. The Terms and Conditions must be accepted.
        if not agree.value:
            message.value = "Please agree to the Terms and Conditions."
            e.page.update()
            return

        busy.visible = True
        e.page.update()

        profile = {
            "full_name": values["full_name"],
            "municipality": municipality.value,
            "barangay": barangay.value or "",
        }
        errors = auth_vm.register(contact.value, password.value, profile)

        busy.visible = False

        if not errors:
            on_done()
            return

        # 3. Problems found by the app (bad format, short password, taken
        # username): outline the field and list every message above the button.
        problems = []
        for key, text in errors.items():
            if key in fields:
                mark(key, True)
                problems.append(f"{labels[key]}: {text}")
            else:
                problems.append(text)
        message.value = "\n".join(problems)
        e.page.update()

    # Pressing Enter in the password field creates the account.
    password.on_submit = handle_register

    form = ft.Column(
        controls=[
            ft.Container(height=8),
            build_logo(),
            ft.Container(height=12),
            _label("Full Name:"),
            full_name,
            _label("Phone Number / Email:"),
            contact,
            _label("Municipality:"),
            municipality_box,
            _label("Barangay:"),
            barangay_box,
            _label("Password:"),
            password,
            ft.Container(height=4),
            ft.Row(
                controls=[
                    agree,
                    ft.Text("Agree to", font_family=BODY_FONT, size=14),
                    ft.TextButton(
                        "Terms and Conditions",
                        on_click=show_terms,
                        style=_link_style(TERMS_LINK_BLUE),
                    ),
                ],
                alignment=ft.MainAxisAlignment.CENTER,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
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
                        style=_link_style(LOGO_BLUE),
                    ),
                ],
                alignment=ft.MainAxisAlignment.CENTER,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=2,
            ),
            ft.Container(height=8),
        ],
        spacing=6,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
    )

    return build_auth_page(form)