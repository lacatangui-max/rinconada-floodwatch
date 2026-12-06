"""Users screen (admin): search accounts, change roles, activate or deactivate."""

import flet as ft

from theme import (
    DISPLAY_FONT,
    INPUT_AUTH,
    SERIF_FONT,
    is_dark,
    primary_btn,
    text_color,
    tile_color,
)
from views.staff_ui import card, chip, logo_row, pill_button, row_get

ROLE_TEXT = {"resident": "Resident", "staff": "Staff", "admin": "Administrator"}
ROLE_ORDER = ("resident", "staff", "admin")

# Sections on the Users screen: (role, heading)
SECTIONS = (
    ("resident", "Residents"),
    ("staff", "Staff"),
    ("admin", "Administrators"),
)


def _pill_bg() -> str:
    return tile_color() if is_dark() else INPUT_AUTH


def build_users_view(page, user_admin_vm, current_user_id, on_back) -> ft.Control:
    """user_admin_vm is a UserAdminViewModel; current_user_id is the admin's id."""
    f = {"text": "", "editing": None}  # editing = id of the user whose role is open
    list_box = ft.Column(spacing=22)

    # update() on a control that is not on the page yet raises an error,
    # so only update after the view has been built.
    mounted = {"on_page": False}

    def say(message):
        page.show_dialog(ft.SnackBar(content=ft.Text(message)))

    def refresh():
        needle = f["text"].lower()
        rows = [
            u
            for u in user_admin_vm.users
            if not needle
            or needle in (row_get(u, "full_name") or "").lower()
            or needle in u["username"].lower()
        ]
        sections = []
        for role, label in SECTIONS:
            group = [u for u in rows if u["role"] == role]
            # While searching, hide sections with no matches.
            if group or not needle:
                sections.append(section(label, group))
        list_box.controls = sections or [
            card(
                ft.Text(
                    "No users match.", font_family=SERIF_FONT, color=text_color()
                )
            )
        ]
        if mounted["on_page"]:
            list_box.update()

    def section(label, group):
        """A heading with a count, then the user cards for that role."""
        heading = ft.Text(
            f"{label} ({len(group)})",
            size=20,
            weight=ft.FontWeight.BOLD,
            font_family=DISPLAY_FONT,
            color=text_color(),
        )
        cards = [user_card(u) for u in group] or [
            ft.Text(
                f"No {label.lower()} yet.",
                font_family=SERIF_FONT,
                color=text_color(),
            )
        ]
        return ft.Column([heading, *cards], spacing=10)

    def toggle_editing(user_id):
        def handler(e):
            f["editing"] = None if f["editing"] == user_id else user_id
            refresh()

        return handler

    def choose_role(user_id, role):
        def handler(e):
            error = user_admin_vm.set_role(user_id, role)
            if error:
                say(error)
            else:
                f["editing"] = None
            refresh()

        return handler

    def toggle_active(user_id, make_active):
        def handler(e):
            error = user_admin_vm.set_active(user_id, make_active)
            if error:
                say(error)
            refresh()

        return handler

    def small_pill(label, on_click=None, selected=False):
        return ft.Container(
            content=ft.Text(
                label,
                size=13,
                font_family=SERIF_FONT,
                color=ft.Colors.WHITE if selected else text_color(),
            ),
            bgcolor=primary_btn() if selected else _pill_bg(),
            border_radius=30,
            padding=ft.Padding(left=16, top=6, right=16, bottom=6),
            alignment=ft.Alignment(0, 0),
            on_click=on_click,
        )

    def user_card(u):
        uid = u["id"]
        is_me = uid == current_user_id
        active = bool(u["is_active"])
        name = row_get(u, "full_name") or u["username"]

        role_pill = small_pill(
            ROLE_TEXT.get(u["role"], u["role"]),
            on_click=None if is_me else toggle_editing(uid),
        )

        if is_me:
            right = small_pill("You")
        else:
            right = small_pill(
                "Deactivate" if active else "Activate",
                on_click=toggle_active(uid, not active),
            )

        title_row = [
            ft.Text(
                name,
                weight=ft.FontWeight.BOLD,
                font_family=DISPLAY_FONT,
                color=text_color(),
            )
        ]
        if not active:
            title_row.append(chip("Inactive", "#F4CDCD", "#B0504E"))

        controls = [
            ft.Row(title_row, spacing=8, wrap=True),
            ft.Text(u["username"], font_family=SERIF_FONT, color=text_color()),
            ft.Row(
                [role_pill, right],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
        ]

        if f["editing"] == uid and not is_me:
            controls.append(
                ft.Row(
                    [
                        small_pill(
                            ROLE_TEXT[r],
                            on_click=choose_role(uid, r),
                            selected=(r == u["role"]),
                        )
                        for r in ROLE_ORDER
                    ],
                    wrap=True,
                    spacing=8,
                )
            )

        return card(ft.Column(controls, spacing=6), radius=16)

    def on_search(e):
        f["text"] = (e.control.value or "").strip()
        refresh()

    search_box = ft.TextField(
        hint_text="Search users",
        border_radius=30,
        filled=True,
        on_change=on_search,
    )

    refresh()
    mounted["on_page"] = True

    return ft.Container(
        content=ft.Column(
            [
                logo_row(),
                ft.Row(
                    [
                        ft.Text(
                            "Users",
                            size=26,
                            weight=ft.FontWeight.BOLD,
                            font_family=DISPLAY_FONT,
                            color=text_color(),
                        ),
                        pill_button("Back", on_back),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                search_box,
                list_box,
            ],
            spacing=12,
            scroll=ft.ScrollMode.AUTO,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
        padding=20,
        expand=True,
    )