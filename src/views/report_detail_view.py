"""Report detail for staff: report info, photo, review history, actions."""

import flet as ft

from theme import DISPLAY_FONT, SERIF_FONT, text_color, tile_color
from views.staff_ui import (
    ACTION_LABEL,
    action_buttons,
    card,
    level_chip,
    local_time,
    logo_row,
    pill_button,
    row_get,
    status_chip,
)


def build_report_detail_view(
    report_vm, report_repo, name_of, report_id, on_back, on_changed
) -> ft.Control:
    report = report_repo.get(report_id)
    if report is None:
        return ft.Container(
            content=ft.Column(
                [
                    logo_row(),
                    ft.Text("That report no longer exists."),
                    pill_button("Back", on_back),
                ]
            ),
            padding=20,
            expand=True,
        )

    who = name_of(report["user_id"])
    municipality = row_get(report, "municipality")
    submitted_at = local_time(
        row_get(report, "created_at") or report["observed_at"]
    )

    photo = (
        ft.Image(
            src=report["photo_path"],
            border_radius=16,
            fit=ft.BoxFit.COVER,
            height=160,
        )
        if row_get(report, "photo_path")
        else ft.Container(
            content=ft.Text(
                "[ No photo attached ]",
                font_family=SERIF_FONT,
                color=text_color(),
            ),
            bgcolor=tile_color(),
            border_radius=16,
            height=140,
            alignment=ft.Alignment(0, 0),
        )
    )

    info = card(
        ft.Column(
            [
                ft.Row(
                    [
                        ft.Text(
                            f"{who}, {municipality}",
                            weight=ft.FontWeight.BOLD,
                            font_family=DISPLAY_FONT,
                            color=text_color(),
                        ),
                        ft.Text(
                            "Resident report",
                            font_family=SERIF_FONT,
                            color=text_color(),
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    wrap=True,
                ),
                ft.Row(
                    [
                        ft.Text(
                            f"Barangay: {row_get(report, 'barangay')}",
                            font_family=SERIF_FONT,
                            color=text_color(),
                        ),
                        ft.Text(
                            f"Observed: {report['observed_at']}",
                            font_family=SERIF_FONT,
                            color=text_color(),
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    wrap=True,
                ),
                ft.Text(
                    report["description"],
                    font_family=SERIF_FONT,
                    color=text_color(),
                ),
                ft.Row([level_chip(report["water_level"])]),
                photo,
            ],
            spacing=8,
        ),
        radius=30,
    )

    lines = [
        ft.Text(
            f"Submitted by {who} - {submitted_at}",
            font_family=SERIF_FONT,
            color=text_color(),
        )
    ]
    for a in report_vm.history(report_id):
        action = ACTION_LABEL.get(
            a["action"], str(a["action"]).replace("_", " ")
        )
        text = f"{action} by {name_of(a['reviewer_id'])}"
        when = row_get(a, "created_at")
        if when:
            text += f" - {local_time(when)}"
        if row_get(a, "note"):
            text += f" ({a['note']})"
        lines.append(
            ft.Text(text, font_family=SERIF_FONT, color=text_color())
        )

    history = card(
        ft.Column(
            [
                ft.Text(
                    "Review history",
                    weight=ft.FontWeight.BOLD,
                    font_family=DISPLAY_FONT,
                    color=text_color(),
                ),
                *lines,
            ],
            spacing=4,
        ),
        radius=16,
    )

    def undo_last(e):
        error = report_vm.undo()
        page = e.page
        on_changed()  # redraw the screen with the restored status
        page.show_dialog(
            ft.SnackBar(content=ft.Text(error or "Status change undone."))
        )

    # Offered only when the latest undoable action was on this report.
    undo_controls = (
        [pill_button("Undo last change", undo_last)]
        if report_vm.can_undo_report(report_id)
        else []
    )

    return ft.Container(
        content=ft.Column(
            [
                logo_row(),
                ft.Row(
                    [pill_button("Back", on_back), status_chip(report["status"])],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                info,
                history,
                ft.Row(
                    [
                        *action_buttons(report_vm, report_id, on_changed),
                        *undo_controls,
                    ],
                    wrap=True,
                    spacing=10,
                ),
            ],
            spacing=14,
            scroll=ft.ScrollMode.AUTO,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
        padding=20,
        expand=True,
    )