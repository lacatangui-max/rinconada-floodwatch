import logging
import os
import sqlite3

import flet as ft

from app_info import APP_NAME, APP_VERSION
from data.advisory_repository import AdvisoryRepository
from data.data_folder import get_db_path
from data.database import connect, init_db
from data.report_repository import ReportRepository
from data.user_repository import UserRepository
from logging_setup import setup_logging
from theme import BREAKPOINT, FONTS, MAX_CONTENT_WIDTH, build_theme
from viewmodels.advisory_viewmodel import AdvisoryViewModel
from viewmodels.auth_viewmodel import AuthViewModel
from viewmodels.report_viewmodel import ReportViewModel
from views.about_view import build_about_view  # ABOUT
from views.advisories_view import build_advisories_view
from views.dashboard_view import build_dashboard_view
from views.login_view import build_login_view
from views.maps_view import build_maps_view
from views.profile_view import build_profile_view
from views.register_view import build_register_view
from views.reports_view import build_reports_view
from views.splash_view import build_splash_view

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

    # Apply the shared look and feel
    page.theme = build_theme()

    # 2. Initialize database and ViewModels
    db_path = get_db_path()

    logger.info("Database path: %s", db_path)
    logger.info(
        "FLET_APP_STORAGE_DATA: %s",
        os.environ.get("FLET_APP_STORAGE_DATA", "Not set"),
    )

    conn = connect(db_path)
    init_db(conn)

    def close_database(e):
        """Close the database connection when the app disconnects."""
        try:
            conn.close()
            logger.info("Database connection closed.")
        except sqlite3.Error:
            logger.exception("Failed to close database connection.")

    page.on_disconnect = close_database

    auth_vm = AuthViewModel(UserRepository(conn))

    report_repo = ReportRepository(conn)
    report_vm = ReportViewModel(report_repo, auth_vm)
    advisory_vm = AdvisoryViewModel(AdvisoryRepository(conn), auth_vm)

    # 3. Page settings
    page.title = APP_NAME
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 0
    page.fonts = FONTS

    state = {
        "tab": 0,
        "about": False,  # ABOUT
        "advisories": False,
        "wide": None,  # layout last drawn: True = rail, False = bottom bar
    }

    # 4. Registration placeholder
    def show_register():
        page.navigation_bar = None
        page.clean()

        register_view = build_register_view(
            auth_vm,
            on_done=registered,
            on_back=lambda e: show_login(),
        )

        page.add(register_view)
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

    # 6. About screen open/close  # ABOUT
    def open_about(e):
        state["about"] = True
        render_app()

    def close_about(e):
        state["about"] = False
        render_app()

    # 7. Advisories screen open/close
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
            return build_dashboard_view(auth_vm, report_vm, open_advisories)

        if title == "Maps":
            return build_maps_view(page, report_vm)

        if title == "Reports":
            return build_reports_view(page, report_vm)

        if title == "Profile":
            if state["about"]:
                return build_about_view(close_about)
            return build_profile_view(page, auth_vm, open_about, log_out)

    # 9. Navigation handler (shared by the bottom bar and the side rail)
    def on_tab_change(e):
        selected_index = int(e.control.selected_index)

        if 0 <= selected_index < len(TABS):
            state["tab"] = selected_index
            state["about"] = False  # ABOUT
            state["advisories"] = False
            render_app()

    # 10. Responsive helper
    def is_wide() -> bool:
        """True when the window is wide enough for the side rail."""
        return (page.width or 0) >= BREAKPOINT

    # 11. Render main application
    def render_app():
        if not auth_vm.is_logged_in:
            return

        page.clean()
        wide = is_wide()
        state["wide"] = wide

        body = ft.Container(
            content=tab_content(state["tab"]),
            padding=20,
            width=MAX_CONTENT_WIDTH if wide else None,
            expand=not wide,
        )

        if wide:
            # Desktop: side rail on the left, content centered in a column
            page.navigation_bar = None
            rail = ft.NavigationRail(
                selected_index=state["tab"],
                label_type=ft.NavigationRailLabelType.ALL,
                destinations=[
                    ft.NavigationRailDestination(icon=icon, label=label)
                    for label, icon in TABS
                ],
                on_change=on_tab_change,
            )
            centered = ft.Row(
                controls=[body],
                alignment=ft.MainAxisAlignment.CENTER,
                vertical_alignment=ft.CrossAxisAlignment.STRETCH,
                expand=True,
            )
            page.add(
                ft.Row(
                    controls=[rail, ft.VerticalDivider(width=1), centered],
                    expand=True,
                )
            )
        else:
            # Phone: bottom navigation bar, content fills the width
            page.navigation_bar = ft.NavigationBar(
                selected_index=state["tab"],
                destinations=[
                    ft.NavigationBarDestination(icon=icon, label=label)
                    for label, icon in TABS
                ],
                on_change=on_tab_change,
            )
            page.add(body)

        page.update()

    # 11b. Splash screen (shown once, when the app starts)
    def show_splash():
        page.navigation_bar = None
        page.clean()
        page.add(build_splash_view(on_start=show_login))
        page.update()

    # 12. Login screen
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

    # 13. Handle window resizing
    def on_resize(e):
        # Redraw only when the layout changes (crossing the breakpoint), so a
        # half-filled form is not wiped on every pixel of resizing.
        if auth_vm.is_logged_in and is_wide() != state["wide"]:
            render_app()

    page.on_resize = on_resize

    # 14. Start application
    show_splash()


if __name__ == "__main__":
    try:
        ft.run(main, assets_dir="assets")
    except Exception:
        logger.exception("Application failed to start.")
        raise