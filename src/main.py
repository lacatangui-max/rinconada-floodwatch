import logging
import os

import flet as ft

from app_info import APP_NAME, APP_VERSION
from data.advisory_repository import AdvisoryRepository
from data.data_folder import get_db_path
from data.database import connect, init_db
from data.report_repository import ReportRepository
from data.user_repository import UserRepository
from logging_setup import setup_logging
from viewmodels.advisory_viewmodel import AdvisoryViewModel
from viewmodels.auth_viewmodel import AuthViewModel
from viewmodels.report_viewmodel import ReportViewModel
from views.about_view import build_about_view  # ABOUT
from views.advisories_view import build_advisories_view
from views.login_view import build_login_view
from views.maps_view import build_maps_view
from views.register_view import build_register_view
from views.reports_view import build_reports_view

logger = logging.getLogger(__name__)

TABS = [
    ("Home", ft.Icons.HOME),
    ("Maps", ft.Icons.MAP),
    ("Reports", ft.Icons.LIST),
    ("Profile", ft.Icons.PERSON),
]


def main(page: ft.Page):
    """Initialize and run Rinconada FloodWatch."""

    # 1. Initialize logging
    log_file = setup_logging()

    logger.info(
        "Starting %s v%s (log: %s)",
        APP_NAME,
        APP_VERSION,
        log_file,
    )

    # 2. Initialize database and ViewModels
    db_path = get_db_path()

    print("===== DATABASE DEBUG =====")
    print("Database path:", db_path)
    print("FLET_APP_STORAGE_DATA:", os.environ.get("FLET_APP_STORAGE_DATA"))
    print("==========================")

    conn = connect(db_path)
    init_db(conn)

    auth_vm = AuthViewModel(UserRepository(conn))

    report_repo = ReportRepository(conn)
    report_vm = ReportViewModel(report_repo, auth_vm)
    advisory_vm = AdvisoryViewModel(AdvisoryRepository(conn), auth_vm)
    
    # 3. Page settings
    page.title = APP_NAME
    page.theme_mode = ft.ThemeMode.LIGHT

    state = {"tab": 0, "about": False, "advisories": False}  # ABOUT

    # 4. Registration placeholder
    def show_register():
        page.navigation_bar = None
        page.clean()

        register_view = build_register_view(
            auth_vm,
            on_done=registered,
            on_back=lambda e: show_login(),
        )

        page.add(
            ft.Container(
                content=register_view,
                padding=24,
                expand=True,
            )
        )
        page.update()

    def registered():
        show_login()
        page.show_dialog(
            ft.SnackBar(content=ft.Text("Account created. Please sign in."))
        )

    # 5. Logout
    def log_out(e):
        auth_vm.logout()
        state["tab"] = 0
        state["about"] = False  # ABOUT
        state["advisories"] = False

        logger.info("User logged out.")
        show_login()

    # 6. Dashboard metric card
    def metric_card(title, value, icon, description):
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

    # 7. Home dashboard
    def build_dashboard():
        user = auth_vm.current_user

        # Read current database totals
        total = report_vm.total_reports
        status_counts = report_vm.count_by_status

        submitted = status_counts.get("submitted", 0)
        under_review = status_counts.get("under_review", 0)
        verified = status_counts.get("verified", 0)
        rejected = status_counts.get("rejected", 0)
        archived = status_counts.get("archived", 0)

        pending = submitted + under_review

        return ft.Column(
            [
                # Welcome header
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
                    on_click=open_advisories,
                ),

                # Dashboard title
                ft.Text(
                    "Flood Monitoring Overview",
                    size=21,
                    weight=ft.FontWeight.BOLD,
                ),

                # Metric cards
                ft.Row(
                    [
                        metric_card(
                            "Total Reports",
                            total,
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

                # Status overview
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
                                ft.Row(
                                    [
                                        ft.Text("Submitted"),
                                        ft.Text(str(submitted)),
                                    ],
                                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                ),
                                ft.Row(
                                    [
                                        ft.Text("Under Review"),
                                        ft.Text(str(under_review)),
                                    ],
                                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                ),
                                ft.Row(
                                    [
                                        ft.Text("Verified"),
                                        ft.Text(str(verified)),
                                    ],
                                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                ),
                                ft.Row(
                                    [
                                        ft.Text("Rejected"),
                                        ft.Text(str(rejected)),
                                    ],
                                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                ),
                                ft.Row(
                                    [
                                        ft.Text("Archived"),
                                        ft.Text(str(archived)),
                                    ],
                                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                                ),
                            ],
                            spacing=14,
                        ),
                    ),
                ),

                ft.Divider(),

                # Quick information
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
                                ft.Row(
                                    [
                                        ft.Icon(
                                            ft.Icons.PERSON,
                                            size=22,
                                        ),
                                        ft.Text(
                                            f"Account: {user['role'].title()}"
                                        ),
                                    ],
                                    spacing=10,
                                ),
                                ft.Row(
                                    [
                                        ft.Icon(
                                            ft.Icons.LOCATION_ON,
                                            size=22,
                                        ),
                                        ft.Text(
                                            f"{user['municipality']} - "
                                            f"{user['barangay']}"
                                        ),
                                    ],
                                    spacing=10,
                                ),
                                ft.Row(
                                    [
                                        ft.Icon(
                                            ft.Icons.INFO_OUTLINE,
                                            size=22,
                                        ),
                                        ft.Text(
                                            f"{APP_NAME} v{APP_VERSION}"
                                        ),
                                    ],
                                    spacing=10,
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

    # 7b. About screen open/close  # ABOUT
    def open_about(e):
        state["about"] = True
        render_app()

    def close_about(e):
        state["about"] = False
        render_app()

    def open_advisories(e):
        state["advisories"] = True
        render_app()

    def close_advisories(e):
        state["advisories"] = False
        render_app()

    # 8. Main tab content
    def tab_content(index):
        user = auth_vm.current_user

        if not user:
            return ft.Text("No user logged in.")

        title = TABS[index][0]

        if title == "Home":
            if state["advisories"]:
                return build_advisories_view(
                    page, advisory_vm, user, close_advisories
                )
            return build_dashboard()

        if title == "Maps":
            return build_maps_view(page, report_vm)

        if title == "Reports":
            return build_reports_view(page, report_vm)

        if title == "Profile":
            if state["about"]:  # ABOUT
                return build_about_view(close_about)  # ABOUT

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
                    ft.Text(
                        f"{user['municipality']} - {user['barangay']}"
                    ),
                    ft.Divider(),
                    ft.Text(
                        "Change Password",
                        size=20,
                        weight=ft.FontWeight.BOLD,
                    ),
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
                    ft.Divider(),
                    ft.Text(
                        f"{APP_NAME} - Version {APP_VERSION}"
                    ),
                    ft.Text("Team Bug Busters"),
                    ft.OutlinedButton(  # ABOUT
                        "About",  # ABOUT
                        icon=ft.Icons.INFO_OUTLINE,  # ABOUT
                        on_click=open_about,  # ABOUT
                    ),  # ABOUT
                    ft.FilledButton(
                        "Log out",
                        icon=ft.Icons.LOGOUT,
                        on_click=log_out,
                    ),
                ],
                spacing=10,
                scroll=ft.ScrollMode.AUTO,
            )

    # 9. Navigation handler
    def on_tab_change(e):
        selected_index = int(e.control.selected_index)

        if 0 <= selected_index < len(TABS):
            state["tab"] = selected_index
            state["about"] = False  # ABOUT
            state["advisories"] = False
            render_app()

    # 10. Render main application
    def render_app():
        if not auth_vm.is_logged_in:
            return

        page.clean()

        content = ft.Container(
            content=tab_content(state["tab"]),
            expand=True,
            padding=20,
        )

        page.navigation_bar = ft.NavigationBar(
            selected_index=state["tab"],
            destinations=[
                ft.NavigationBarDestination(
                    icon=icon,
                    label=label,
                )
                for label, icon in TABS
            ],
            on_change=on_tab_change,
        )

        page.add(content)
        page.update()

    # 11. Login screen
    def show_login():
        page.navigation_bar = None
        page.clean()

        login_view = build_login_view(
            auth_vm,
            render_app,
            show_register,
        )

        page.add(
            ft.Container(
                content=login_view,
                padding=24,
                expand=True,
            )
        )

        page.update()

    # 12. Handle window resizing
    def on_resize(e):
        if auth_vm.is_logged_in:
            render_app()

    page.on_resize = on_resize

    # 13. Start application
    show_login()


if __name__ == "__main__":
    try:
        ft.run(main)
    except Exception:
        logger.exception("Application failed to start.")
        raise