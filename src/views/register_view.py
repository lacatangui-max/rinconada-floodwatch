"""Register view: draws the sign-up form and forwards it to AuthViewModel."""

import flet as ft

from constants import MUNICIPALITIES


def build_register_view(auth_vm, on_done, on_back) -> ft.Control:
    """Return the sign-up screen.

    on_done is called after a successful sign-up; on_back returns to login.
    """

    full_name = ft.TextField(label="Full name", width=360)
    contact = ft.TextField(label="Email or phone number", width=360)
    municipality = ft.Dropdown(
        label="Municipality",
        options=[ft.DropdownOption(key=name, text=name) for name in MUNICIPALITIES],
        width=360,
    )
    barangay = ft.TextField(label="Barangay", width=360)
    password = ft.TextField(
        label="Password (at least 8 characters)",
        password=True,
        can_reveal_password=True,
        width=360,
    )
    message = ft.Text("", color=ft.Colors.ERROR)

    fields = {
        "full_name": full_name,
        "username": contact,
        "municipality": municipality,
        "barangay": barangay,
        "password": password,
    }

    def handle_register(e):
        profile = {
            "full_name": (full_name.value or "").strip(),
            "municipality": municipality.value,
            "barangay": (barangay.value or "").strip(),
        }
        errors = auth_vm.register(contact.value, password.value, profile)

        for field in fields.values():
            field.error_text = None
        message.value = ""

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

    return ft.Column(
        [
            ft.Text("Rinconada FloodWatch", size=16),
            ft.Text("Create your account", size=28, weight=ft.FontWeight.BOLD),
            full_name,
            contact,
            municipality,
            barangay,
            password,
            message,
            ft.FilledButton("Sign up", on_click=handle_register),
            ft.TextButton("Already have an account? Sign in", on_click=on_back),
        ],
        width=360,
        spacing=12,
        scroll=ft.ScrollMode.AUTO,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
    )