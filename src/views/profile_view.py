"""Profile view: account details, Change Password, About and Log out."""

import flet as ft

from app_info import APP_NAME, APP_VERSION


def build_profile_view(page: ft.Page, auth_vm, on_about, on_logout) -> ft.Control:
    """Build the Profile screen.

    on_about opens the About screen; on_logout signs the user out.
    """
    user = auth_vm.current_user

    current_password = ft.TextField(
        label="Current Password",
        password=True,
        can_reveal_password=True,
        width=350,
    )

    new_password = ft.TextField(
        label="New Password",
        password=True,
        can_reveal_password=True,
        width=350,
    )

    confirm_password = ft.TextField(
        label="Confirm New Password",
        password=True,
        can_reveal_password=True,
        width=350,
    )

    password_message = ft.Text("")

    def handle_change_password(e):
        result = auth_vm.change_password(
            current_password.value,
            new_password.value,
            confirm_password.value,
        )

        if result is not None:
            password_message.value = result
            password_message.color = ft.Colors.ERROR
        else:
            password_message.value = "Password changed successfully!"
            password_message.color = ft.Colors.GREEN

            current_password.value = ""
            new_password.value = ""
            confirm_password.value = ""

        page.update()

    return ft.Column(
        [
            ft.Text(
                user["full_name"] or user["username"],
                size=24,
                weight=ft.FontWeight.BOLD,
            ),
            ft.Text(f"Role: {user['role'].title()}"),
            ft.Text(f"{user['municipality']} - {user['barangay']}"),
            ft.Divider(),
            ft.Text(
                "Change Password",
                size=20,
                weight=ft.FontWeight.BOLD,
            ),
            ft.Text("Your new password must contain at least 8 characters."),
            current_password,
            new_password,
            confirm_password,
            ft.FilledButton(
                "Update Password",
                icon=ft.Icons.LOCK_RESET,
                on_click=handle_change_password,
            ),
            password_message,
            ft.Divider(),
            ft.Text(f"{APP_NAME} - Version {APP_VERSION}"),
            ft.Text("Team Bug Busters"),
            ft.OutlinedButton(
                "About",
                icon=ft.Icons.INFO_OUTLINE,
                on_click=on_about,
            ),
            ft.FilledButton(
                "Log out",
                icon=ft.Icons.LOGOUT,
                on_click=on_logout,
            ),
        ],
        spacing=10,
        scroll=ft.ScrollMode.AUTO,
    )