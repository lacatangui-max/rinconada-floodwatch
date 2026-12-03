"""Dashboard view: report totals, status overview and quick information."""

import flet as ft

from app_info import APP_NAME, APP_VERSION


def metric_card(title, value, icon, description):
    """One summary card with an icon, a number and a short description."""
    return ft.Container(
        content=ft.Column(
            [
                ft.Row(
                    [
                        ft.Icon(icon, size=28),
                        ft.Text(
                            title,
                            size=14,
                            weight=ft.FontWeight.BOLD,
                        ),
                    ],
                    spacing=10,
                ),
                ft.Text(
                    str(value),
                    size=32,
                    weight=ft.FontWeight.BOLD,
                ),
                ft.Text(
                    description,
                    size=12,
                    color=ft.Colors.GREY,
                ),
            ],
            spacing=8,
        ),
        padding=18,
        border=ft.Border.all(1, ft.Colors.OUTLINE_VARIANT),
        border_radius=12,
        bgcolor=ft.Colors.SURFACE,
        width=230,
    )


def status_row(label, count):
    """One 'label ... number' line in the status overview."""
    return ft.Row(
        [ft.Text(label), ft.Text(str(count))],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
    )


def info_row(icon, text):
    """One icon + text line in Quick Information."""
    return ft.Row([ft.Icon(icon, size=22), ft.Text(text)], spacing=10)


def build_dashboard_view(auth_vm, report_vm, on_advisories) -> ft.Control:
    """Build the Home dashboard. on_advisories opens the Advisories screen."""
    user = auth_vm.current_user

    status_counts = report_vm.count_by_status
    submitted = status_counts.get("submitted", 0)
    under_review = status_counts.get("under_review", 0)
    verified = status_counts.get("verified", 0)
    rejected = status_counts.get("rejected", 0)
    archived = status_counts.get("archived", 0)
    pending = submitted + under_review

    return ft.Column(
        [
            ft.Column(
                [
                    ft.Text(
                        f"Welcome, {user['full_name'] or user['username']}!",
                        size=26,
                        weight=ft.FontWeight.BOLD,
                    ),
                    ft.Text(
                        "Here's an overview of community-reported "
                        "flood incidents in Rinconada."
                    ),
                ],
                spacing=6,
            ),
            ft.Divider(),
            ft.FilledButton(
                "Advisories",
                icon=ft.Icons.CAMPAIGN,
                on_click=on_advisories,
            ),
            ft.Text(
                "Flood Monitoring Overview",
                size=21,
                weight=ft.FontWeight.BOLD,
            ),
            ft.Row(
                [
                    metric_card(
                        "Total Reports",
                        report_vm.total_reports,
                        ft.Icons.ASSESSMENT,
                        "All recorded incidents",
                    ),
                    metric_card(
                        "Pending Reports",
                        pending,
                        ft.Icons.PENDING_ACTIONS,
                        "Awaiting review",
                    ),
                    metric_card(
                        "Verified Reports",
                        verified,
                        ft.Icons.VERIFIED,
                        "Confirmed incidents",
                    ),
                    metric_card(
                        "Rejected Reports",
                        rejected,
                        ft.Icons.CANCEL_OUTLINED,
                        "Rejected submissions",
                    ),
                ],
                wrap=True,
                spacing=12,
                run_spacing=12,
            ),
            ft.Divider(),
            ft.Text(
                "Report Status Overview",
                size=20,
                weight=ft.FontWeight.BOLD,
            ),
            ft.Card(
                content=ft.Container(
                    padding=18,
                    content=ft.Column(
                        [
                            status_row("Submitted", submitted),
                            status_row("Under Review", under_review),
                            status_row("Verified", verified),
                            status_row("Rejected", rejected),
                            status_row("Archived", archived),
                        ],
                        spacing=14,
                    ),
                ),
            ),
            ft.Divider(),
            ft.Text(
                "Quick Information",
                size=20,
                weight=ft.FontWeight.BOLD,
            ),
            ft.Card(
                content=ft.Container(
                    padding=18,
                    content=ft.Column(
                        [
                            info_row(
                                ft.Icons.PERSON,
                                f"Account: {user['role'].title()}",
                            ),
                            info_row(
                                ft.Icons.LOCATION_ON,
                                f"{user['municipality']} - {user['barangay']}",
                            ),
                            info_row(
                                ft.Icons.INFO_OUTLINE,
                                f"{APP_NAME} v{APP_VERSION}",
                            ),
                        ],
                        spacing=12,
                    ),
                ),
            ),
        ],
        spacing=16,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )