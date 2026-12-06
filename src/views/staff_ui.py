"""Small shared pieces for the staff and admin screens."""

from datetime import datetime, timedelta

import flet as ft

from constants import WATER_LEVEL_LABELS
from theme import (
    CHIP_COMMUNITY,
    CHIP_LEVEL,
    CHIP_LEVEL_TEXT,
    CHIP_VERIFIED,
    DISPLAY_FONT,
    LOGO_FONT,
    LOGO_RED,
    RADIUS_PILL,
    SERIF_FONT,
    glass_border,
    glass_color,
    glass_shadow,
    logo_blue,
    logo_flood,
    primary_btn,
    text_color,
)

# From viewmodels/workflow.py:
#   submitted -> under_review, rejected
#   under_review -> verified, rejected
#   verified -> archived
#   rejected -> submitted
# "Closed" reports no longer need a decision, so they leave the pending count.
CLOSED = ("verified", "rejected", "archived")

STATUS_TEXT = {
    "submitted": "Community report",
    "under_review": "Under review",
    "verified": "Verified report",
    "rejected": "Rejected report",
    "archived": "Archived report",
}

# Button label for moving a report TO each status.
ACTION_LABEL = {
    "submitted": "Reopen",
    "under_review": "Under review",
    "verified": "Verify",
    "rejected": "Reject",
    "archived": "Archive",
}


def row_get(row, key, default=""):
    try:
        return row[key] if row[key] is not None else default
    except (KeyError, IndexError, TypeError):
        return default


def level_label(key) -> str:
    try:
        return str(WATER_LEVEL_LABELS[key])
    except (KeyError, TypeError):
        return str(key).replace("_", " ").title()


def time_ago(value) -> str:
    try:
        then = datetime.fromisoformat(str(value))
    except ValueError:
        return str(value)
    secs = (datetime.now() - then).total_seconds()
    if secs < 60:
        return "just now"
    if secs < 3600:
        return f"{int(secs // 60)} min ago"
    if secs < 86400:
        return f"{int(secs // 3600)} hr ago"
    return f"{int(secs // 86400)} d ago"


def local_time(value) -> str:
    """Show a database UTC timestamp in Philippine time, like 'Dec 04 08:10'."""
    try:
        utc = datetime.fromisoformat(str(value))
    except ValueError:
        return str(value)
    return (utc + timedelta(hours=8)).strftime("%b %d %H:%M")


def shadow(blur=8, op=0.2):
    return ft.BoxShadow(
        blur_radius=blur,
        color=ft.Colors.with_opacity(op, ft.Colors.BLACK),
        offset=ft.Offset(0, 3),
    )


def card(content, radius=24, padding=16, on_click=None) -> ft.Container:
    return ft.Container(
        content=content,
        bgcolor=glass_color(),
        border=glass_border(),
        border_radius=radius,
        padding=padding,
        shadow=glass_shadow(soft=True),
        on_click=on_click,
    )


def chip(text, bg, fg) -> ft.Container:
    return ft.Container(
        content=ft.Text(text, size=12, font_family=SERIF_FONT, color=fg),
        bgcolor=bg,
        border_radius=RADIUS_PILL,
        padding=ft.Padding(left=12, top=3, right=12, bottom=3),
    )


def status_chip(status) -> ft.Container:
    text = STATUS_TEXT.get(status, str(status).replace("_", " ").title())
    if status == "verified":
        return chip(text, CHIP_VERIFIED, ft.Colors.BLACK)
    if status in ("rejected", "archived"):
        return chip(text, CHIP_LEVEL, CHIP_LEVEL_TEXT)
    return chip(text, CHIP_COMMUNITY, ft.Colors.BLACK)


def level_chip(level) -> ft.Container:
    return chip(
        f"Reported level : {level_label(level)}", CHIP_LEVEL, CHIP_LEVEL_TEXT
    )


def pill_button(label, on_click, primary=False) -> ft.Container:
    return ft.Container(
        content=ft.Text(
            label,
            weight=ft.FontWeight.BOLD,
            font_family=DISPLAY_FONT,
            color=ft.Colors.WHITE if primary else text_color(),
        ),
        bgcolor=primary_btn()
        if primary
        else ft.Colors.with_opacity(0.15, ft.Colors.GREY),
        border_radius=RADIUS_PILL,
        padding=ft.Padding(left=18, top=8, right=18, bottom=8),
        alignment=ft.Alignment(0, 0),
        on_click=on_click,
    )


def action_buttons(report_vm, report_id, on_done) -> list:
    """Buttons for the moves the current user may make on this report."""
    buttons = []
    for status in report_vm.allowed_next_statuses(report_id):

        def go(e, s=status):
            error = report_vm.change_status(report_id, s)
            if error:
                e.page.show_dialog(ft.SnackBar(content=ft.Text(error)))
            on_done()

        label = ACTION_LABEL.get(status, status.replace("_", " ").title())
        buttons.append(pill_button(label, go, primary=(status == "verified")))
    return buttons


def logo_row() -> ft.Row:
    return ft.Row(
        [
            ft.Text("Rinconada", size=26, font_family=LOGO_FONT, color=logo_blue()),
            ft.Text("Flood", size=22, font_family=LOGO_FONT, color=logo_flood()),
            ft.Text("Watch", size=22, font_family=LOGO_FONT, color=LOGO_RED),
        ],
        alignment=ft.MainAxisAlignment.CENTER,
        spacing=6,
    )