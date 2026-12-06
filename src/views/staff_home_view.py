"""Home for staff and admin: review summary, stats, shortcuts, oldest pending."""

import flet as ft

from theme import (
    CHIP_COMMUNITY,
    CHIP_LEVEL,
    CHIP_LEVEL_TEXT,
    DISPLAY_FONT,
    HEADING_FONT,
    RADIUS_CARD,
    RADIUS_PILL,
    SERIF_FONT,
    STAT_RED,
    glass_border,
    glass_color,
    glass_shadow,
    link_color,
    primary_btn,
    stat_green,
    text_color,
)
from views.components import build_header_logo


def _n(count, word) -> str:
    """'1 report', '2 reports'."""
    return word if count == 1 else f"{word}s"


def _shadow(blur=8, op=0.2, dy=3) -> ft.BoxShadow:
    return ft.BoxShadow(
        blur_radius=blur,
        color=ft.Colors.with_opacity(op, ft.Colors.BLACK),
        offset=ft.Offset(0, dy),
    )


def _card(content) -> ft.Container:
    """One card style for the whole screen."""
    return ft.Container(
        content=content,
        bgcolor=glass_color(),
        border=glass_border(),
        border_radius=RADIUS_CARD,
        padding=16,
        shadow=glass_shadow(soft=True),
    )


def _heading(value, size=18) -> ft.Text:
    return ft.Text(
        value,
        size=size,
        weight=ft.FontWeight.BOLD,
        font_family=DISPLAY_FONT,
        color=text_color(),
    )


def _black_button(label, on_click) -> ft.Container:
    return ft.Container(
        content=ft.Text(label, font_family=HEADING_FONT, color=ft.Colors.WHITE),
        alignment=ft.Alignment(0, 0),
        bgcolor=primary_btn(),
        border_radius=RADIUS_PILL,
        padding=ft.Padding(left=20, top=12, right=20, bottom=12),
        on_click=on_click,
        expand=True,
    )


def _action_button(label, icon, on_click) -> ft.Container:
    return ft.Container(
        content=ft.Row(
            [
                ft.Icon(icon, size=20, color=text_color()),
                ft.Text(
                    label,
                    font_family=DISPLAY_FONT,
                    weight=ft.FontWeight.BOLD,
                    color=text_color(),
                ),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            spacing=8,
        ),
        bgcolor=glass_color(0.88),
        border=glass_border(),
        border_radius=RADIUS_PILL,
        padding=ft.Padding(left=16, top=12, right=16, bottom=12),
        shadow=_shadow(blur=6, dy=2),
        on_click=on_click,
        expand=True,
    )


def _stat_tile(number, label, color, on_click=None) -> ft.Container:
    return ft.Container(
        content=ft.Column(
            [
                ft.Text(
                    str(number),
                    size=30,
                    weight=ft.FontWeight.BOLD,
                    font_family=DISPLAY_FONT,
                    color=color,
                ),
                ft.Text(
                    label,
                    size=13,
                    weight=ft.FontWeight.BOLD,
                    font_family=DISPLAY_FONT,
                    color=color,
                    text_align=ft.TextAlign.CENTER,
                ),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=0,
        ),
        bgcolor=glass_color(0.8),
        border=glass_border(),
        border_radius=RADIUS_CARD,
        padding=10,
        expand=True,
        height=100,
        alignment=ft.Alignment(0, 0),
        shadow=_shadow(blur=6, op=0.25, dy=2),
        ink=True,
        on_click=on_click,
    )


def _chip(text, bg, fg) -> ft.Container:
    return ft.Container(
        content=ft.Text(text, size=12, font_family=SERIF_FONT, color=fg),
        bgcolor=bg,
        border_radius=RADIUS_PILL,
        padding=ft.Padding(left=12, top=3, right=12, bottom=3),
    )


def _data_row(label, value) -> ft.Row:
    return ft.Row(
        [
            ft.Text(label, font_family=SERIF_FONT, color=text_color()),
            ft.Text(
                value,
                font_family=SERIF_FONT,
                weight=ft.FontWeight.BOLD,
                color=text_color(),
            ),
        ],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
    )


def build_staff_home_view(
    user,
    stats: dict,
    oldest: dict | None,
    on_open_queue,
    on_post_advisory,
    on_manage_users,
    on_review,
    on_community=None,
    on_verified=None,
    on_advisories=None,
) -> ft.Control:
    """stats = {pending, community, verified, advisories, reports,
                users: {"resident": n, "staff": n, "admin": n}}
    oldest = {name, municipality, description, level, age} or None.
    """
    is_admin = user["role"] == "admin"
    try:
        first = (user["full_name"] or "").split()[0]
    except (KeyError, IndexError):
        first = ""
    greeting = f"Hi, {first or ('Admin' if is_admin else 'Staff')}"
    subtitle = (
        "Administrator \u00b7 All municipalities"
        if is_admin
        else "Authorized community staff"
    )

    header = ft.Row([build_header_logo()], alignment=ft.MainAxisAlignment.CENTER)

    greeting_block = ft.Column(
        [
            ft.Text(
                greeting,
                size=28,
                weight=ft.FontWeight.BOLD,
                font_family=DISPLAY_FONT,
                color=text_color(),
            ),
            ft.Text(subtitle, font_family=SERIF_FONT, color=text_color()),
        ],
        spacing=0,
    )

    # ---------- needs review ----------
    pending = stats.get("pending", 0)
    pending_text = (
        "All caught up"
        if pending == 0
        else f"{pending} {_n(pending, 'report')} waiting"
    )
    needs_review = _card(
        ft.Column(
            [
                _heading("Needs review", 20),
                ft.Text(pending_text, font_family=SERIF_FONT, color=text_color()),
                ft.Row([_black_button("Open review queue", on_open_queue)]),
            ],
            spacing=8,
        )
    )

    # ---------- stat tiles ----------
    community = stats.get("community", 0)
    verified = stats.get("verified", 0)
    advisories = stats.get("advisories", 0)
    tiles = ft.Row(
        [
            _stat_tile(
                community,
                f"Community {_n(community, 'report')}",
                STAT_RED,
                on_click=on_community,
            ),
            _stat_tile(
                verified,
                f"Verified {_n(verified, 'report')}",
                stat_green(),
                on_click=on_verified,
            ),
            _stat_tile(
                advisories,
                "Official advisory live"
                if advisories == 1
                else "Official advisories live",
                link_color(),
                on_click=on_advisories,
            ),
        ],
        spacing=10,
    )

    # ---------- shortcuts ----------
    if is_admin:
        actions = ft.Row(
            [
                _action_button("Post advisory", ft.Icons.CAMPAIGN, on_post_advisory),
                _action_button("Manage users", ft.Icons.PEOPLE, on_manage_users),
            ],
            spacing=12,
        )
    else:
        actions = ft.Row(
            [_action_button("Post advisory", ft.Icons.CAMPAIGN, on_post_advisory)]
        )

    controls = [header, greeting_block, needs_review, tiles, actions]

    # ---------- system data (admin only) ----------
    if is_admin:
        u = stats.get("users", {})
        residents = u.get("resident", 0)
        staff = u.get("staff", 0)
        admins = u.get("admin", 0)
        total = residents + staff + admins
        controls.append(
            _card(
                ft.Column(
                    [
                        _heading("System data"),
                        _data_row(
                            "Users",
                            f"{total} ({residents} {_n(residents, 'resident')}, "
                            f"{staff} staff, {admins} {_n(admins, 'admin')})",
                        ),
                        _data_row("Reports", str(stats.get("reports", 0))),
                        _data_row("Advisories", str(advisories)),
                    ],
                    spacing=6,
                )
            )
        )

    # ---------- oldest pending ----------
    controls.append(_heading("Oldest pending report"))
    if oldest:
        controls.append(
            _card(
                ft.Column(
                    [
                        ft.Row(
                            [
                                ft.Text(
                                    f"{oldest['name']}, {oldest['municipality']}",
                                    weight=ft.FontWeight.BOLD,
                                    font_family=DISPLAY_FONT,
                                    color=text_color(),
                                ),
                                ft.Text(
                                    oldest["age"],
                                    font_family=SERIF_FONT,
                                    color=text_color(),
                                    size=12,
                                ),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        ),
                        ft.Text(
                            oldest["description"],
                            font_family=SERIF_FONT,
                            color=text_color(),
                        ),
                        ft.Row(
                            [
                                _chip(
                                    "Community report",
                                    CHIP_COMMUNITY,
                                    ft.Colors.BLACK,
                                ),
                                _chip(
                                    f"Reported level : {oldest['level']}",
                                    CHIP_LEVEL,
                                    CHIP_LEVEL_TEXT,
                                ),
                            ],
                            wrap=True,
                            spacing=8,
                        ),
                        ft.Row(
                            [
                                ft.Container(
                                    content=ft.Text(
                                        "Review",
                                        color=ft.Colors.WHITE,
                                        weight=ft.FontWeight.BOLD,
                                        font_family=DISPLAY_FONT,
                                    ),
                                    bgcolor=primary_btn(),
                                    border_radius=RADIUS_PILL,
                                    padding=ft.Padding(
                                        left=20, top=8, right=20, bottom=8
                                    ),
                                    on_click=lambda e: on_review(oldest),
                                )
                            ]
                        ),
                    ],
                    spacing=8,
                )
            )
        )
    else:
        controls.append(
            _card(
                ft.Text(
                    "No reports are waiting for review.",
                    font_family=SERIF_FONT,
                    color=text_color(),
                )
            )
        )

    return ft.Container(
        content=ft.Column(
            controls,
            spacing=14,
            scroll=ft.ScrollMode.AUTO,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
        padding=ft.Padding(left=20, top=24, right=20, bottom=20),
        expand=True,
    )