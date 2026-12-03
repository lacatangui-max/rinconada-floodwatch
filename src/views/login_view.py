"""Login view: draws the form and forwards the action to AuthViewModel."""

import flet as ft


def build_login_view(auth_vm, on_success, on_register) -> ft.Control:
    """Return the login screen. on_success and on_register switch screens."""
    contact = ft.TextField(label="Email or phone number")
    password = ft.TextField(
        label="Password", password=True, can_reveal_password=True
    )
    message = ft.Text("", color=ft.Colors.ERROR)

    def handle_sign_in(e):
        error = auth_vm.login(contact.value, password.value)
        if error is None:
            on_success()
            return
        message.value = error
        message.update()

    return ft.Column(
        [
            ft.Text("Welcome back", size=28, weight=ft.FontWeight.BOLD),
            contact,
            password,
            message,
            ft.FilledButton("Sign in", on_click=handle_sign_in),
            ft.TextButton("No account yet? Sign up", on_click=lambda e: on_register()),
        ],
        width=360,
        spacing=12,
    )