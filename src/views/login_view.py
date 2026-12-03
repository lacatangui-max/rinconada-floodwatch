
"""Login view: draws the form and forwards the action to AuthViewModel."""

import flet as ft


def build_login_view(auth_vm, on_success, on_register) -> ft.Control:
    """Return the login screen. on_success and on_register switch screens."""

    contact = ft.TextField(
        label="Email or phone number",
        width=360,
    )

    password = ft.TextField(
        label="Password",
        password=True,
        can_reveal_password=True,
        width=360,
    )

    message = ft.Text("", color=ft.Colors.ERROR)

    def handle_sign_in(e):
        print("===== SIGN IN BUTTON CLICKED =====")
        print("Entered username:", contact.value)

        error = auth_vm.login(contact.value, password.value)

        print("Login result:", error)

        if error is None:
            print("Login successful. Opening application...")
            on_success()
            return

        print("Login failed:", error)
        message.value = error
        message.update()

    return ft.Column(
        [
            ft.Text("Rinconada FloodWatch", size=16),
            ft.Text(
                "Welcome back",
                size=28,
                weight=ft.FontWeight.BOLD,
            ),
            contact,
            password,
            message,
            ft.FilledButton(
                "Sign in",
                on_click=handle_sign_in,
            ),
            ft.TextButton(
                "No account yet? Sign up",
                on_click=lambda e: on_register(),
            ),
        ],
        width=360,
        spacing=12,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
    )
