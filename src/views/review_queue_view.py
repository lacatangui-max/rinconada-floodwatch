"""Review queue: search, status chips, filters and report cards for staff."""

import flet as ft

from constants import MUNICIPALITIES, WATER_LEVEL_LABELS
from theme import DISPLAY_FONT, SERIF_FONT, primary_btn, text_color
from views.staff_ui import (
    CLOSED,
    action_buttons,
    card,
    level_chip,
    level_label,
    logo_row,
    pill_button,
    row_get,
    status_chip,
    time_ago,
)

TABS = [
    ("Community", "pending"),
    ("Verified", "verified"),
    ("Rejected", "rejected"),
    ("All", "all"),
]


def build_review_queue_view(
    report_vm,
    search,
    name_of,
    on_back,
    on_open,
    start_tab="pending",
    live=None,
) -> ft.Control:
    """search is report_repo.search; name_of(user_id) returns a display name.

    When live is given, the queue subscribes to the report ViewModel and
    redraws itself whenever the shared state changes.
    """
    f = {
        "tab": start_tab if start_tab in {key for _, key in TABS} else "pending",
        "text": "",
        "municipality": "",
        "level": "",
        "date_from": "",
        "date_to": "",
    }
    list_box = ft.Column(spacing=12)
    chips_row = ft.Row(wrap=True, spacing=8)

    # False until the view is on the page. Calling update() on a control that
    # is not on the page yet raises an error, so we only update afterwards.
    mounted = {"on_page": False}

    def matching():
        rows = search(
            text=f["text"] or None,
            water_level=f["level"] or None,
            municipality=f["municipality"] or None,
            date_from=f["date_from"] or None,
            # "~" sorts after any digit, so the whole end day is included
            date_to=(f["date_to"] + "~") if f["date_to"] else None,
        )
        if f["tab"] == "pending":
            return [r for r in rows if r["status"] not in CLOSED]
        if f["tab"] == "all":
            return list(rows)
        return [r for r in rows if r["status"] == f["tab"]]

    def refresh():
        rows = matching()
        list_box.controls = [report_card(r) for r in rows] or [
            card(
                ft.Text(
                    "No reports match.",
                    font_family=SERIF_FONT,
                    color=text_color(),
                )
            )
        ]
        chips_row.controls = [tab_chip(label, key) for label, key in TABS]
        if mounted["on_page"]:
            list_box.update()
            chips_row.update()

    def on_state_change():
        """Redraw after the shared report state changed."""
        # The shared state also notifies on logout; nothing to draw then.
        if not report_vm._auth.is_logged_in:
            return
        refresh()

    def tab_chip(label, key):
        selected = f["tab"] == key

        def pick(e):
            f["tab"] = key
            refresh()

        return ft.Container(
            content=ft.Text(
                label,
                weight=ft.FontWeight.BOLD,
                font_family=DISPLAY_FONT,
                color=ft.Colors.WHITE if selected else text_color(),
            ),
            bgcolor=primary_btn()
            if selected
            else ft.Colors.with_opacity(0.15, ft.Colors.GREY),
            border_radius=30,
            padding=ft.Padding(left=16, top=8, right=16, bottom=8),
            on_click=pick,
        )

    def report_card(r):
        buttons = ft.Row(
            action_buttons(report_vm, r["id"], refresh), wrap=True, spacing=8
        )
        who = name_of(r["user_id"])
        return card(
            ft.Column(
                [
                    ft.Row(
                        [
                            ft.Text(
                                f"{who}, {row_get(r, 'municipality')}",
                                weight=ft.FontWeight.BOLD,
                                font_family=DISPLAY_FONT,
                                color=text_color(),
                            ),
                            ft.Text(
                                time_ago(r["observed_at"]),
                                size=12,
                                font_family=SERIF_FONT,
                                color=text_color(),
                            ),
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                    ft.Text(
                        r["description"],
                        font_family=SERIF_FONT,
                        color=text_color(),
                    ),
                    ft.Row(
                        [status_chip(r["status"]), level_chip(r["water_level"])],
                        wrap=True,
                        spacing=8,
                    ),
                    buttons,
                ],
                spacing=8,
            ),
            on_click=lambda e, rid=r["id"]: on_open(rid),
        )

    def set_field(key):
        def handler(e):
            f[key] = (e.control.value or "").strip()
            refresh()

        return handler

    search_box = ft.TextField(
        hint_text="Search reports",
        border_radius=30,
        filled=True,
        on_change=set_field("text"),
    )
    muni = ft.Dropdown(
        hint_text="All municipalities",
        filled=True,
        border_radius=30,
        expand=True,
        options=[ft.DropdownOption(key="", text="All municipalities")]
        + [ft.DropdownOption(key=m, text=m) for m in MUNICIPALITIES],
        on_select=set_field("municipality"),
    )
    levels = (
        WATER_LEVEL_LABELS
        if isinstance(WATER_LEVEL_LABELS, dict)
        else {k: k for k in WATER_LEVEL_LABELS}
    )
    level = ft.Dropdown(
        hint_text="All levels",
        filled=True,
        border_radius=30,
        expand=True,
        options=[ft.DropdownOption(key="", text="All levels")]
        + [ft.DropdownOption(key=k, text=level_label(k)) for k in levels],
        on_select=set_field("level"),
    )
    date_from = ft.TextField(
        hint_text="From date (YYYY-MM-DD)",
        border_radius=30,
        filled=True,
        expand=True,
        on_change=set_field("date_from"),
    )
    date_to = ft.TextField(
        hint_text="To date (YYYY-MM-DD)",
        border_radius=30,
        filled=True,
        expand=True,
        on_change=set_field("date_to"),
    )

    # First fill happens before the view is on the page, so no update() here.
    refresh()
    mounted["on_page"] = True

    # Redraw the queue whenever the shared report state changes. The app drops
    # this subscription before it redraws the page.
    if live:
        live.bind(report_vm, on_state_change)

    return ft.Container(
        content=ft.Column(
            [
                logo_row(),
                ft.Row(
                    [
                        ft.Text(
                            "Review queue",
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
                chips_row,
                ft.Row([muni, level], spacing=10),
                ft.Row([date_from, date_to], spacing=10),
                list_box,
            ],
            spacing=12,
            scroll=ft.ScrollMode.AUTO,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
        padding=20,
        expand=True,
    )