
"""Profile view: account info, preferences, About, Change Password and Log out."""

import flet as ft

from app_info import APP_NAME, APP_VERSION
from constants import MUNICIPALITIES
from theme import RADIUS_GLASS, glass_border, glass_color, glass_shadow
from views.account_info_editor import build_account_info
from views.components import build_header_logo


def build_profile_view(
    page: ft.Page, auth_vm, settings_vm, on_about, on_logout, on_theme_change=None
) -> ft.Control:
    """Build the Profile screen.

    on_about opens the About screen; on_logout signs the user out;
    on_theme_change redraws the whole app after dark mode is toggled.
    """
    user = auth_vm.current_user
    dark = page.theme_mode == ft.ThemeMode.DARK

    def get_field(key, default=""):
        try:
            return user[key] or default
        except (KeyError, IndexError):
            return default

    def role_label() -> str:
        """Show the real role: Resident, Staff or Administrator."""
        role = str(get_field("role", "resident")).strip().lower()
        labels = {
            "resident": "Resident",
            "staff": "Staff",
            "admin": "Administrator",
            "administrator": "Administrator",
        }
        return labels.get(role, role.title())

    def card(title: str, controls: list) -> ft.Container:
        """A frosted-glass card, like the greeting screen's."""
        return ft.Container(
            content=ft.Column(
                [ft.Text(title, size=18, weight=ft.FontWeight.W_900), *controls],
                spacing=10,
            ),
            bgcolor=glass_color(),
            border=glass_border(),
            border_radius=RADIUS_GLASS,
            padding=20,
            shadow=glass_shadow(),
        )

    # ---------- responsive content width ----------
    screen_width = page.width or 420
    content_width = max(0, min(420, screen_width - 32))

    # ---------- header ----------
    header = build_header_logo()

    # ---------- name + role ----------
    name_block = ft.Column(
        [
            ft.Text(
                (get_field("full_name") or get_field("username")).upper(),
                size=22,
                weight=ft.FontWeight.W_900,
            ),
            ft.Text(role_label()),
        ],
        spacing=2,
    )

    # ---------- account information ----------
    account_card = card(
        "ACCOUNT INFORMATION",
        [
            build_account_info(page, auth_vm, on_theme_change),
        ],
    )

    # ---------- preferences ----------
    def toggle_dark_mode(e):
        enabled = bool(e.control.value)
        settings_vm.set_dark_mode(enabled)
        page.theme_mode = ft.ThemeMode.DARK if enabled else ft.ThemeMode.LIGHT

        if on_theme_change:
            on_theme_change()
        else:
            page.update()

    def on_default_municipality_change(e):
        settings_vm.set_default_municipality(e.control.value)

    municipality_names = list(MUNICIPALITIES)
    default_value = settings_vm.default_municipality() or get_field("municipality")

    preferences_card = card(
        "PREFERENCES",
        [
            ft.Row(
                [
                    ft.Text("Dark mode", weight=ft.FontWeight.BOLD),
                    ft.Switch(value=dark, on_change=toggle_dark_mode),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            *(
                [
                    ft.Text(
                        "DEFAULT MUNICIPALITY",
                        size=13,
                        weight=ft.FontWeight.BOLD,
                    ),
                    ft.Dropdown(
                        options=[
                            ft.DropdownOption(key=m, text=m)
                            for m in municipality_names
                        ],
                        value=(
                            default_value
                            if default_value in municipality_names
                            else None
                        ),
                        filled=True,
                        border_radius=10,
                        border_color=ft.Colors.TRANSPARENT,
                        on_select=on_default_municipality_change,
                    ),
                ]
                if str(get_field("role", "resident")).strip().lower()
                == "resident"
                else []
            ),
        ],
    )

    # ---------- about ----------
    about_card = card(
        "About",
        [
            ft.Text(f"{APP_NAME} - Version {APP_VERSION}"),
            ft.Text("Team Bug Busters"),
            ft.OutlinedButton(
                "About",
                icon=ft.Icons.INFO_OUTLINE,
                on_click=on_about,
            ),
        ],
    )

    # ---------- change password ----------
    current_password = ft.TextField(
        label="Current Password",
        password=True,
        can_reveal_password=True,
        border_radius=10,
    )
    new_password = ft.TextField(
        label="New Password",
        password=True,
        can_reveal_password=True,
        border_radius=10,
    )
    confirm_password = ft.TextField(
        label="Confirm New Password",
        password=True,
        can_reveal_password=True,
        border_radius=10,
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

    password_card = card(
        "CHANGE PASSWORD",
        [
            ft.ExpansionTile(
                title=ft.Text("Update your password"),
                controls=[
                    ft.Container(
                        content=ft.Column(
                            [
                                ft.Text(
                                    "Your new password must contain at least 8 characters."
                                ),
                                current_password,
                                new_password,
                                confirm_password,
                                ft.FilledButton(
                                    "Update Password",
                                    icon=ft.Icons.LOCK_RESET,
                                    on_click=handle_change_password,
                                ),
                                password_message,
                            ],
                            spacing=10,
                        ),
                        padding=ft.Padding(
                            left=0,
                            top=0,
                            right=0,
                            bottom=10,
                        ),
                    )
                ],
            )
        ],
    )

    logout_button = ft.FilledButton(
        "Log out",
        icon=ft.Icons.LOGOUT,
        on_click=on_logout,
    )

    # ---------- page layout ----------
    content = ft.Column(
        [
            header,
            name_block,
            account_card,
            preferences_card,
            about_card,
            password_card,
            logout_button,
        ],
        spacing=20,
        scroll=ft.ScrollMode.AUTO,
        width=content_width,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
    )

    return ft.Container(
        content=ft.Row(
            [content],
            alignment=ft.MainAxisAlignment.CENTER,
        ),
        expand=True,
    )
