
"""Editable account info block for the Profile screen (all roles).

Shows Phone Number/Email and Barangay/Municipality with an Edit info button.
Edit info swaps in a form (full name, contact, municipality, barangay).
Drop the returned control into the Account Information card.
"""

import flet as ft

from constants import BARANGAYS, MUNICIPALITIES
from theme import SERIF_FONT, text_color


def build_account_info(page: ft.Page, auth_vm, on_saved=None) -> ft.Control:
    """on_saved redraws the app after a successful save (pass render_app)."""
    user = auth_vm.current_user

    def get_field(key, default=""):
        try:
            return user[key] or default
        except (KeyError, IndexError):
            return default

    municipality = get_field("municipality")
    barangay = get_field("barangay")

    def line(value: str) -> ft.Text:
        return ft.Text(
            value,
            font_family=SERIF_FONT,
            color=text_color(),
            expand=True,
        )

    # Fill the available width instead of sizing to the longest text.
    body = ft.Column(
        spacing=10,
        expand=True,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
    )

    name_field = ft.TextField(
        label="Full name",
        border_radius=10,
    )
    contact_field = ft.TextField(
        label="Phone Number/Email",
        border_radius=10,
    )
    barangay_field = ft.Dropdown(
        label="Barangay",
        border_radius=10,
    )
    message = ft.Text("", color=ft.Colors.ERROR)

    def load_barangays(selected_municipality, selected=None):
        names = list(BARANGAYS.get(selected_municipality or "", []))

        # Keep the saved barangay selectable even if it is not in the list.
        if selected and selected not in names:
            names.append(selected)

        barangay_field.options = [
            ft.DropdownOption(key=n, text=n) for n in names
        ]
        barangay_field.value = selected if selected in names else None
        barangay_field.disabled = not names

    def on_municipality_change(e):
        load_barangays(e.control.value)
        page.update()

    municipality_field = ft.Dropdown(
        label="Municipality",
        options=[
            ft.DropdownOption(key=m, text=m)
            for m in MUNICIPALITIES
        ],
        border_radius=10,
        on_select=on_municipality_change,
    )

    def show_info():
        place = f"{barangay or 'Not set'}, {municipality or 'Not set'}"

        body.controls = [
            line(f"Phone Number/Email: {get_field('username')}"),
            line(f"Barangay/Municipality: {place}"),
            ft.Row(
                [
                    ft.OutlinedButton(
                        "Edit info",
                        icon=ft.Icons.EDIT,
                        on_click=start_edit,
                    )
                ],
            ),
        ]

    def start_edit(e):
        name_field.value = get_field("full_name")
        contact_field.value = get_field("username")

        municipality_field.value = (
            municipality if municipality in MUNICIPALITIES else None
        )

        load_barangays(municipality, barangay)

        for field in (
            name_field,
            contact_field,
            municipality_field,
            barangay_field,
        ):
            field.error_text = None

        message.value = ""

        body.controls = [
            name_field,
            contact_field,
            municipality_field,
            barangay_field,
            message,
            ft.Row(
                [
                    ft.TextButton("Cancel", on_click=cancel_edit),
                    ft.FilledButton(
                        "Save changes",
                        on_click=save_edit,
                    ),
                ],
                alignment=ft.MainAxisAlignment.END,
            ),
        ]

        page.update()

    def cancel_edit(e):
        show_info()
        page.update()

    def save_edit(e):
        errors = auth_vm.update_profile(
            contact_field.value,
            name_field.value,
            municipality_field.value,
            barangay_field.value,
        )

        name_field.error_text = errors.get("full_name")
        contact_field.error_text = errors.get("username")
        municipality_field.error_text = errors.get("municipality")
        barangay_field.error_text = errors.get("barangay")

        known = {
            "full_name",
            "username",
            "municipality",
            "barangay",
        }

        message.value = " ".join(
            text
            for key, text in errors.items()
            if key not in known
        )

        if errors:
            page.update()
            return

        # Saved: redraw so the name, role line and info show the new values.
        if on_saved:
            on_saved()
        else:
            page.update()

        page.show_dialog(
            ft.SnackBar(
                content=ft.Text("Your info was updated.")
            )
        )

    show_info()
    return body
