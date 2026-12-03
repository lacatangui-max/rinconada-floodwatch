"""About screen: app name, release version, purpose, team, and technologies."""

import flet as ft

from app_info import APP_NAME, APP_VERSION

TECHNOLOGIES = [
    "Python 3.12+",
    "Flet (UI framework)",
    "SQLite (database)",
    "flet-map and OpenStreetMap (maps)",
    "MVVM architecture",
    "pytest and Ruff (testing and linting)",
]


def build_about_view(on_back):
    """Build the About screen. `on_back` is called when Back is pressed."""
    return ft.Column(
        [
            ft.TextButton(
                "Back to Profile",
                icon=ft.Icons.ARROW_BACK,
                on_click=on_back,
            ),
            ft.Text(
                APP_NAME,
                size=26,
                weight=ft.FontWeight.BOLD,
            ),
            ft.Text(f"Release version: {APP_VERSION}"),
            ft.Divider(),
            ft.Text(
                "Purpose",
                size=20,
                weight=ft.FontWeight.BOLD,
            ),
            ft.Text(
                "Rinconada FloodWatch is a community-based flood reporting "
                "and information mapping app for selected areas of Rinconada, "
                "Camarines Sur, Philippines. Residents submit flood "
                "observations, and authorized staff review and verify them."
            ),
            ft.Text(
                "The app shows community-reported incidents only. "
                "It does not detect floods automatically.",
                color=ft.Colors.GREY,
            ),
            ft.Divider(),
            ft.Text(
                "Development Team",
                size=20,
                weight=ft.FontWeight.BOLD,
            ),
            ft.Text("Team Bug Busters"),
            ft.Divider(),
            ft.Text(
                "Technologies Used",
                size=20,
                weight=ft.FontWeight.BOLD,
            ),
            ft.Column(
                [
                    ft.Row(
                        [
                            ft.Icon(ft.Icons.CHECK_CIRCLE_OUTLINE, size=20),
                            ft.Text(tech),
                        ],
                        spacing=10,
                    )
                    for tech in TECHNOLOGIES
                ],
                spacing=8,
            ),
            ft.Divider(),
            ft.Text(
                "All data shown in this app is synthetic demo data.",
                size=12,
                color=ft.Colors.GREY,
            ),
        ],
        spacing=10,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )