
"""Reports view: submit, search, filter, edit, and review flood reports."""

from datetime import datetime

import flet as ft

from constants import MUNICIPALITIES, WATER_LEVEL_LABELS


def build_reports_view(page: ft.Page, report_vm) -> ft.Control:
    """Build the community flood reports screen."""

    user = report_vm._auth.current_user
    user_id = user["id"]
    is_staff = report_vm.is_staff

    # ----- Form fields -----

    location_field = ft.TextField(
        label="Location name",
        hint_text="Example: Near the public market",
    )

    municipality_field = ft.Dropdown(
        label="Municipality",
        options=[
            ft.DropdownOption(key=name, text=name)
            for name in MUNICIPALITIES
        ],
        value=(
            user["municipality"]
            if user["municipality"] in MUNICIPALITIES
            else None
        ),
         col={"xs": 12, "sm": 6},
    )

    barangay_field = ft.TextField(
        label="Barangay",
        value=user["barangay"] or "",
        col={"xs": 12, "sm": 6},
    )

    latitude_field = ft.TextField(
        label="Latitude",
        hint_text="Example: 13.425",
        keyboard_type=ft.KeyboardType.NUMBER,
        expand=True,
    )

    longitude_field = ft.TextField(
        label="Longitude",
        hint_text="Example: 123.412",
        keyboard_type=ft.KeyboardType.NUMBER,
        expand=True,
    )

    water_level_field = ft.Dropdown(
        label="Water level",
        options=[
            ft.DropdownOption(key=key, text=label)
            for key, label in WATER_LEVEL_LABELS.items()
        ],
    )

    observed_at_field = ft.TextField(
        label="Observation date and time",
        value=datetime.now().strftime("%Y-%m-%d %H:%M"),
        hint_text="YYYY-MM-DD HH:MM",
    )

    description_field = ft.TextField(
        label="Description",
        hint_text="Describe the flooding and what you observed.",
        multiline=True,
        min_lines=3,
        max_lines=5,
    )

    form_message = ft.Text(color=ft.Colors.ERROR)
    editing_id = {"value": None}

    # ----- Search and filters -----

    search_field = ft.TextField(
        label="Search reports",
        hint_text="Search by location or description",
        prefix_icon=ft.Icons.SEARCH,
    )

    status_filter = ft.Dropdown(
        label="Status",
        value="",
        options=[
            ft.DropdownOption(key="", text="All statuses"),
            ft.DropdownOption(key="submitted", text="Submitted"),
            ft.DropdownOption(key="under_review", text="Under Review"),
            ft.DropdownOption(key="verified", text="Verified"),
            ft.DropdownOption(key="rejected", text="Rejected"),
            ft.DropdownOption(key="archived", text="Archived"),
        ],
        expand=True,
    )

    water_filter = ft.Dropdown(
        label="Water level",
        value="",
        options=[
            ft.DropdownOption(key="", text="All water levels"),
            *[
                ft.DropdownOption(key=key, text=label)
                for key, label in WATER_LEVEL_LABELS.items()
            ],
        ],
        expand=True,
    )

    report_list = ft.Column(spacing=12)

    # ----- Helpers -----

    def show_message(message, color=ft.Colors.ERROR):
        form_message.value = message
        form_message.color = color
        page.update()

    def clear_form():
        editing_id["value"] = None
        location_field.value = ""
        latitude_field.value = ""
        longitude_field.value = ""
        water_level_field.value = None
        observed_at_field.value = datetime.now().strftime(
            "%Y-%m-%d %H:%M"
        )
        description_field.value = ""
        municipality_field.value = (
            user["municipality"]
            if user["municipality"] in MUNICIPALITIES
            else None
        )
        barangay_field.value = user["barangay"] or ""
        form_message.value = ""
        save_button.text = "Submit report"
        page.update()

    def apply_filters(e=None):
        report_vm.set_filter(
            text=search_field.value,
            status=status_filter.value,
            water_level=water_filter.value,
        )
        refresh_reports()

    def clear_all_filters(e=None):
        search_field.value = ""
        status_filter.value = ""
        water_filter.value = ""
        report_vm.clear_filters()
        refresh_reports()

    def start_edit(report):
        editing_id["value"] = report["id"]
        location_field.value = report["location_name"]
        municipality_field.value = report["municipality"] or None
        barangay_field.value = report["barangay"] or ""
        latitude_field.value = str(report["latitude"])
        longitude_field.value = str(report["longitude"])
        water_level_field.value = report["water_level"]
        observed_at_field.value = report["observed_at"]
        description_field.value = report["description"]
        form_message.value = "Editing report. Update the fields below."
        form_message.color = ft.Colors.BLUE
        save_button.text = "Save changes"
        page.update()

    # ----- Submit and edit -----

    def save_report(e):
        location = location_field.value or ""
        municipality = municipality_field.value
        barangay = barangay_field.value or ""
        latitude = latitude_field.value
        longitude = longitude_field.value
        water_level = water_level_field.value
        observed_at = observed_at_field.value or ""
        description = description_field.value or ""

        if editing_id["value"] is None:
            errors = report_vm.submit_report(
                location_name=location,
                latitude=latitude,
                longitude=longitude,
                water_level=water_level,
                description=description,
                observed_at=observed_at,
                municipality=municipality,
                barangay=barangay,
            )
        else:
            errors = report_vm.edit_report(
                report_id=editing_id["value"],
                location_name=location,
                latitude=latitude,
                longitude=longitude,
                water_level=water_level,
                description=description,
                observed_at=observed_at,
                municipality=municipality,
                barangay=barangay,
            )

        if errors:
            message = "\n".join(errors.values())
            show_message(message)
            return

        clear_form()
        refresh_reports()
        show_message(
            "Report saved successfully!",
            ft.Colors.GREEN,
        )

    save_button = ft.FilledButton(
        "Submit report",
        icon=ft.Icons.SEND,
        on_click=save_report,
    )

    def cancel_edit(e):
        clear_form()

    cancel_button = ft.OutlinedButton(
        "Cancel",
        on_click=cancel_edit,
    )

    # ----- Delete and undo -----

    def delete_report(report_id):
        error = report_vm.delete_report(report_id)

        if error:
            show_message(error)
            return

        refresh_reports()
        show_message(
            "Report deleted. You can undo this action.",
            ft.Colors.GREEN,
        )

    def undo_last_action(e):
        error = report_vm.undo()

        if error:
            show_message(error)
            return

        refresh_reports()
        show_message("Previous action successfully undone.", ft.Colors.GREEN)

    # ----- Staff review -----

    def review_report(report_id, new_status):
        error = report_vm.change_status(
            report_id,
            new_status,
            note=f"Status changed to {new_status}.",
        )

        if error:
            show_message(error)
            return

        refresh_reports()
        show_message(
            f"Report status changed to {new_status.replace('_', ' ').title()}.",
            ft.Colors.GREEN,
        )

    # ----- Report cards -----

    def make_report_card(report):
        report_id = report["id"]
        owner_can_manage = (
            is_staff or report["user_id"] == user_id
        )

        water_label = WATER_LEVEL_LABELS.get(
            report["water_level"],
            report["water_level"],
        )

        status_label = report["status"].replace("_", " ").title()

        card_content = [
            ft.Row(
                [
                    ft.Text(
                        report["location_name"],
                        size=18,
                        weight=ft.FontWeight.BOLD,
                        expand=True,
                    ),
                    ft.Text(
                        status_label,
                        color=ft.Colors.BLUE,
                        weight=ft.FontWeight.BOLD,
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            ft.Text(
                f"{report['municipality']} · {report['barangay']}"
            ),
            ft.Text(f"Water level: {water_label}"),
            ft.Text(f"Observed: {report['observed_at']}"),
            ft.Text(
                f"Coordinates: {report['latitude']}, "
                f"{report['longitude']}"
            ),
            ft.Text(report["description"]),
        ]

        action_buttons = []

        if owner_can_manage:
            action_buttons.extend(
                [
                    ft.OutlinedButton(
                        "Edit",
                        icon=ft.Icons.EDIT,
                        on_click=lambda e, r=report: start_edit(r),
                    ),
                    ft.OutlinedButton(
                        "Delete",
                        icon=ft.Icons.DELETE,
                        on_click=lambda e, rid=report_id: delete_report(rid),
                    ),
                ]
            )

        if is_staff:
            next_statuses = report_vm.allowed_next_statuses(report_id)

            for next_status in next_statuses:
                action_buttons.append(
                    ft.OutlinedButton(
                        next_status.replace("_", " ").title(),
                        on_click=lambda e, rid=report_id, s=next_status:
                            review_report(rid, s),
                    )
                )

        if action_buttons:
            card_content.append(
                ft.Row(
                    action_buttons,
                    wrap=True,
                    spacing=8,
                )
            )

        return ft.Card(
            content=ft.Container(
                content=ft.Column(
                    card_content,
                    spacing=8,
                ),
                padding=16,
            )
        )

    # ----- Refresh report list -----

    def refresh_reports():
        reports = report_vm.reports

        report_list.controls.clear()

        if not reports:
            report_list.controls.append(
                ft.Container(
                    content=ft.Column(
                        [
                            ft.Icon(
                                ft.Icons.FLOOD,
                                size=42,
                                color=ft.Colors.GREY,
                            ),
                            ft.Text(
                                "No flood reports found.",
                                size=16,
                                weight=ft.FontWeight.BOLD,
                            ),
                            ft.Text(
                                "Submit a report or adjust your filters."
                            ),
                        ],
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=8,
                    ),
                    padding=30,
                    alignment=ft.Alignment.CENTER,
                )
            )
        else:
            report_list.controls.extend(
                make_report_card(report) for report in reports
            )

        page.update()

    # ----- Build screen -----

    def half(control):
        """Half the row on wide screens, full row on phones."""
        control.expand = True
        return ft.Container(
            content=ft.Row([control]),
            col={"xs": 12, "sm": 6},
        )

    water_level_field.expand = True

    form_card = ft.Card(
        content=ft.Container(
            content=ft.Column(
                [
                    ft.Text(
                        "Submit a Flood Report",
                        size=20,
                        weight=ft.FontWeight.BOLD,
                    ),
                    location_field,
                    ft.ResponsiveRow(
                        [half(municipality_field), half(barangay_field)],
                        spacing=10,
                        run_spacing=10,
                    ),
                    ft.ResponsiveRow(
                        [half(latitude_field), half(longitude_field)],
                        spacing=10,
                        run_spacing=10,
                    ),
                    ft.Row([water_level_field]),
                    observed_at_field,
                    description_field,
                    form_message,
                    ft.Row(
                        [
                            save_button,
                            cancel_button,
                        ],
                        wrap=True,
                    ),
                ],
                spacing=12,
                horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
            ),
            padding=18,
        )
    )

    filters_card = ft.Card(
        content=ft.Container(
            content=ft.Column(
                [
                    ft.Text(
                        "Search and Filter Reports",
                        size=18,
                        weight=ft.FontWeight.BOLD,
                    ),
                    search_field,
                    ft.ResponsiveRow(
                        [half(status_filter), half(water_filter)],
                        spacing=10,
                        run_spacing=10,
                    ),
                    ft.Row(
                        [
                            ft.FilledButton(
                                "Apply filters",
                                icon=ft.Icons.FILTER_LIST,
                                on_click=apply_filters,
                            ),
                            ft.TextButton(
                                "Clear filters",
                                on_click=clear_all_filters,
                            ),
                        ],
                        wrap=True,
                    ),
                ],
                spacing=10,
            ),
            padding=18,
        )
    )

    header = ft.Row(
        [
            ft.Column(
                [
                    ft.Text(
                        "Flood Reports",
                        size=26,
                        weight=ft.FontWeight.BOLD,
                    ),
                    ft.Text(
                        "Community-reported flood incidents in Rinconada."
                    ),
                ],
                expand=True,
                spacing=4,
            ),
            ft.IconButton(
                icon=ft.Icons.REFRESH,
                tooltip="Refresh reports",
                on_click=lambda e: refresh_reports(),
            ),
        ],
    )

    undo_row = ft.Row(
        [
            ft.Text(
                "Undo your last delete or review action.",
                size=12,
                color=ft.Colors.GREY,
                expand=True,
            ),
            ft.OutlinedButton(
                "Undo",
                icon=ft.Icons.UNDO,
                on_click=undo_last_action,
                disabled=not report_vm.can_undo,
            ),
        ],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
    )

    refresh_reports()

    return ft.Column(
        [
            header,
            form_card,
            filters_card,
            undo_row,
            ft.Text(
                "Reported Incidents",
                size=20,
                weight=ft.FontWeight.BOLD,
            ),
            report_list,
        ],
        spacing=14,
        expand=True,
        scroll=ft.ScrollMode.AUTO,
    )
