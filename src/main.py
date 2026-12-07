import logging
import os
import sqlite3

import flet as ft

from app_info import APP_NAME, APP_VERSION
from data.advisory_repository import AdvisoryRepository
from data.data_folder import get_db_path
from data.database import connect, init_db
from data.report_repository import ReportRepository
from data.settings_repository import SettingsRepository
from data.user_repository import UserRepository
from logging_setup import setup_logging
from theme import (
    BREAKPOINT,
    FONTS,
    MAX_CONTENT_WIDTH,
    build_theme,
    nav_color,
    set_dark,
    themed_background,
)
from viewmodels.advisory_viewmodel import AdvisoryViewModel
from viewmodels.auth_viewmodel import AuthViewModel
from viewmodels.home_stats_viewmodel import HomeStatsViewModel
from viewmodels.observable import LiveBindings
from viewmodels.report_viewmodel import ReportViewModel
from viewmodels.settings_viewmodel import SettingsViewModel
from viewmodels.user_admin_viewmodel import UserAdminViewModel
from views.about_view import build_about_view  # ABOUT
from views.advisories_view import build_advisories_view
from views.dashboard_view import build_dashboard_view
from views.first_admin_view import build_first_admin_view
from views.greeting_view import build_greeting_view
from views.hotlines_view import build_hotlines_view
from views.login_view import build_login_view
from views.maps_view import build_maps_view
from views.post_advisory_view import build_post_advisory_view
from views.profile_view import build_profile_view
from views.register_view import build_register_view
from views.report_detail_view import build_report_detail_view
from views.reports_view import build_reports_view
from views.review_queue_view import build_review_queue_view
from views.splash_view import build_splash_view, logo_size_for
from views.staff_home_view import build_staff_home_view
from views.staff_ui import CLOSED
from views.users_view import build_users_view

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

    user_repo = UserRepository(conn)
    auth_vm = AuthViewModel(user_repo)
    settings_repo = SettingsRepository(conn)
    settings_vm = SettingsViewModel(settings_repo, auth_vm)

    report_repo = ReportRepository(conn)
    report_vm = ReportViewModel(report_repo, auth_vm)
    advisory_repo = AdvisoryRepository(conn)
    advisory_vm = AdvisoryViewModel(advisory_repo, auth_vm)
    user_admin_vm = UserAdminViewModel(user_repo, auth_vm)

    home_stats_vm = HomeStatsViewModel(
        user_repo, report_repo, advisory_repo, closed=CLOSED
    )

    def name_of(user_id) -> str:
        """Display name for a user id (used on report cards and history)."""
        row = user_repo.get(user_id)
        if row is None:
            return "Unknown"
        return row["full_name"] or row["username"]

    # 3. Page settings
    page.title = APP_NAME
    page.theme = build_theme()
    page.dark_theme = build_theme()
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 0
    page.fonts = FONTS

    # Views subscribe to ViewModels through this object while they are on
    # screen. clear_page() drops those subscriptions before every redraw, so a
    # view that is gone never receives updates.
    live_bindings = LiveBindings()

    def clear_page():
        """Drop old view subscriptions, then clear the page."""
        live_bindings.clear()
        page.clean()

    state = {
        "tab": 0,
        "about": False,  # ABOUT
        "advisories": False,
        "hotlines": False,
        "review": None,  # None, "queue" or "detail" (staff and admin Home)
        "queue_tab": "pending",  # tab the review queue opens on
        "report_id": None,  # which report the detail screen shows
        "users": False,  # admin Users screen
        "post_advisory": False,  # staff and admin Post advisory form
        "wide": None,  # layout last drawn: True = rail, False = bottom bar
        "in_app": False,  # True only while the main tabs are on screen
        "on_splash": False,  # True while the splash screen is showing
        "splash_size": None,  # logo size last drawn on the splash
    }

    # 4. Registration screen
    def show_register():
        state["in_app"] = False
        page.navigation_bar = None
        clear_page()
        page.add(
            themed_background(
                build_register_view(
                    auth_vm,
                    on_done=registered,
                    on_back=lambda e: show_login(),
                )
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
        # The login screens are light-only, so go back to light mode.
        page.theme_mode = ft.ThemeMode.LIGHT
        set_dark(False)
        state["tab"] = 0
        state["about"] = False  # ABOUT
        state["advisories"] = False
        state["hotlines"] = False
        state["review"] = None
        state["report_id"] = None
        state["users"] = False
        state["post_advisory"] = False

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

    def go_reports(e):
        state["tab"] = 2
        state["about"] = False
        state["advisories"] = False
        state["hotlines"] = False
        state["review"] = None
        state["users"] = False
        state["post_advisory"] = False
        render_app()

    def go_home(e):
        state["tab"] = 0
        state["about"] = False
        state["advisories"] = False
        state["hotlines"] = False
        state["review"] = None
        state["users"] = False
        state["post_advisory"] = False
        render_app()

    def open_hotlines(e):
        state["hotlines"] = True
        render_app()

    def close_hotlines(e):
        state["hotlines"] = False
        render_app()

    # 7b. Review queue and report detail (staff and admin)
    def open_queue(e=None):
        state["review"] = "queue"
        render_app()

    def queue_at(tab):
        """Open the review queue on a given tab (pending, verified, ...)."""

        def handler(e=None):
            state["queue_tab"] = tab
            open_queue()

        return handler

    def close_review(e=None):
        state["review"] = None
        render_app()

    def open_users(e=None):
        state["users"] = True
        render_app()

    def close_users(e=None):
        state["users"] = False
        render_app()

    def open_post_advisory(e=None):
        state["post_advisory"] = True
        render_app()

    def close_post_advisory(e=None):
        state["post_advisory"] = False
        render_app()

    def view_all_advisories(e=None):
        state["post_advisory"] = False
        state["advisories"] = True
        render_app()

    def open_detail(report_id):
        state["review"] = "detail"
        state["report_id"] = report_id
        render_app()

    def coming_soon(name):
        def handler(e=None):
            page.show_dialog(
                ft.SnackBar(content=ft.Text(f"{name} is coming next."))
            )

        return handler

    # 8. Main tab content
    def tab_content(index):
        user = auth_vm.current_user

        if not user:
            return ft.Text("No user logged in.")

        title = TABS[index][0]

        if title == "Home":
            if state["hotlines"]:
                return build_hotlines_view(close_hotlines)
            if state["advisories"]:
                return build_advisories_view(
                    page, advisory_vm, user, close_advisories
                )
            if user["role"] in ("staff", "admin"):
                if state["post_advisory"]:
                    return build_post_advisory_view(
                        page, advisory_vm, close_post_advisory, view_all_advisories
                    )
                if state["users"] and user["role"] == "admin":
                    return build_users_view(
                        page, user_admin_vm, user["id"], close_users
                    )
                if state["review"] == "queue":
                    return build_review_queue_view(
                        report_vm,
                        report_repo.search,
                        name_of,
                        close_review,
                        open_detail,
                        state["queue_tab"],
                        live_bindings,
                    )
                if state["review"] == "detail":
                    return build_report_detail_view(
                        report_vm,
                        report_repo,
                        name_of,
                        state["report_id"],
                        lambda e: open_queue(),
                        render_app,
                    )
                stats, oldest = home_stats_vm.summary()
                return build_staff_home_view(
                    user,
                    stats,
                    oldest,
                    on_open_queue=queue_at("pending"),
                    on_post_advisory=open_post_advisory,
                    on_manage_users=open_users,
                    on_review=lambda r: open_detail(r["id"]),
                    on_community=queue_at("pending"),
                    on_verified=queue_at("verified"),
                    on_advisories=open_advisories,
                )
            return build_dashboard_view(
                auth_vm,
                report_vm,
                open_advisories,
                go_reports,
                open_hotlines,
                live_bindings,
            )

        if title == "Maps":
            return build_maps_view(page, report_vm)

        if title == "Reports":
            return build_reports_view(
                page,
                report_vm,
                go_home,
                settings_vm.default_municipality(),
                live_bindings,
            )

        if title == "Profile":
            if state["about"]:
                return build_about_view(close_about)
            # render_app is passed so the dark mode switch redraws the app
            return build_profile_view(
                page, auth_vm, settings_vm, open_about, log_out, render_app
            )

    # 9. Navigation handler (shared by the bottom bar and the side rail)
    def on_tab_change(e):
        selected_index = int(e.control.selected_index)

        if 0 <= selected_index < len(TABS):
            state["tab"] = selected_index
            state["about"] = False  # ABOUT
            state["advisories"] = False
            state["hotlines"] = False
            state["review"] = None
            state["users"] = False
            state["post_advisory"] = False
            render_app()

    # 10. Responsive helper
    def is_wide() -> bool:
        """True when the window is wide enough for the side rail."""
        return (page.width or 0) >= BREAKPOINT

    # 11. Render main application
    def render_app():
        if not auth_vm.is_logged_in:
            return

        # Tell the shared palette (theme.py) whether to draw light or dark.
        set_dark(page.theme_mode == ft.ThemeMode.DARK)

        clear_page()
        wide = is_wide()
        state["wide"] = wide
        state["in_app"] = True

        body = ft.Container(
            content=tab_content(state["tab"]),
            padding=0
            if state["tab"] == 0 and not state["advisories"] and not state["hotlines"]
            else 20,
            width=MAX_CONTENT_WIDTH if wide else None,
            expand=not wide,
        )

        if wide:
            # Desktop: side rail on the left, content centered in a column
            page.navigation_bar = None
            rail = ft.NavigationRail(
                selected_index=state["tab"],
                label_type=ft.NavigationRailLabelType.ALL,
                bgcolor=ft.Colors.with_opacity(0.85, nav_color()),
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
                themed_background(
                    ft.Row(
                        controls=[rail, ft.VerticalDivider(width=1), centered],
                        expand=True,
                    )
                )
            )
        else:
            # Phone: bottom navigation bar, content fills the width
            page.navigation_bar = ft.NavigationBar(
                selected_index=state["tab"],
                bgcolor=nav_color(),
                indicator_color=ft.Colors.TRANSPARENT,
                destinations=[
                    ft.NavigationBarDestination(icon=icon, label=label.upper())
                    for label, icon in TABS
                ],
                on_change=on_tab_change,
            )
            page.add(themed_background(body))

    def enter_app():
        """Apply the user's saved theme, then show the main tabs."""
        dark = settings_vm.dark_mode()
        page.theme_mode = ft.ThemeMode.DARK if dark else ft.ThemeMode.LIGHT
        render_app()

    # 12. Greeting screen (shown after every sign-in)
    def first_name() -> str:
        user = auth_vm.current_user
        try:
            full = user["full_name"]
        except (KeyError, IndexError, TypeError):
            full = getattr(user, "full_name", "")
        parts = (full or "").split()
        return parts[0] if parts else "there"

    def show_greeting():
        state["in_app"] = False
        page.navigation_bar = None
        clear_page()
        page.add(
            themed_background(
                build_greeting_view(first_name(), on_start=enter_app, page=page),
                decor=False,
            )
        )
        page.update()

    # 12b. First-run admin setup (only when no administrator exists)
    def show_first_admin():
        state["in_app"] = False
        page.navigation_bar = None
        clear_page()
        page.add(
            themed_background(
                build_first_admin_view(auth_vm, on_done=admin_created)
            )
        )
        page.update()

    def admin_created():
        show_login()
        page.show_dialog(
            ft.SnackBar(
                content=ft.Text("Administrator created. Please sign in.")
            )
        )

    def start_flow(e=None):
        """After the splash: first-run admin setup, or the normal login."""
        state["on_splash"] = False
        if auth_vm.needs_first_admin():
            show_first_admin()
        else:
            show_login()

    # 13. Splash screen (shown once, when the app starts)
    def show_splash():
        state["in_app"] = False
        state["on_splash"] = True
        state["splash_size"] = logo_size_for(page.width)
        page.navigation_bar = None
        clear_page()
        page.add(build_splash_view(on_start=start_flow, page_width=page.width))
        page.update()

    # 14. Login screen: a successful sign-in goes to the greeting
    def show_login():
        state["in_app"] = False
        page.navigation_bar = None
        clear_page()
        page.add(
            themed_background(
                build_login_view(
                    auth_vm,
                    show_greeting,
                    show_register,
                )
            )
        )
        page.update()

    # 15. Handle window resizing
    def on_resize(e):
        # The splash is rebuilt when the window width changes enough to need
        # a different logo size, so the logo and button always fit.
        if state["on_splash"]:
            if logo_size_for(page.width) != state["splash_size"]:
                show_splash()
            return
        # Redraw only while the main tabs are showing, and only when the
        # layout changes, so greeting, login and half-filled forms stay put.
        if state["in_app"] and is_wide() != state["wide"]:
            render_app()

    page.on_resize = on_resize

    # 16. Start application
    show_splash()


if __name__ == "__main__":
    try:
        ft.run(main, assets_dir="assets")
    except Exception:
        logger.exception("Application failed to start.")
        raise