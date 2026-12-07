"""Reports view: submit, search, filter, edit, and review flood reports.

Residents see the report form. Staff and admins do not submit reports:
they see the filters and the report list, with review actions.
"""

import logging
from datetime import datetime

import flet as ft

from constants import BARANGAYS, MUNICIPALITIES, WATER_LEVEL_LABELS
from theme import (
    DISPLAY_FONT,
    HEADING_FONT,
    RADIUS_CARD,
    RADIUS_PILL,
    SERIF_FONT,
    accent_text,
    card_color,
    glass_border,
    glass_color,
    glass_shadow,
    heading_color,
    primary_btn,
    selected_chip,
    text_color,
    tile_color,
)
from viewmodels.geo import coordinates_for, location_label
from views.components import (
    build_header_logo,
    form_label,
    pill_dropdown,
    pill_field,
    shadowed,
    soft_shadow,
)

logger = logging.getLogger(__name__)

DATE_FORMAT = "%Y-%m-%d %H:%M"
SUBMIT_TEXT = "REPORT NOW"
EDIT_TEXT = "SAVE CHANGES"


def _now() -> str:
    return datetime.now().strftime(DATE_FORMAT)


def _panel(content: ft.Control) -> ft.Container:
    """A rounded card with a soft shadow (light grey, or navy in dark mode)."""
    return ft.Container(
        content=content,
        bgcolor=glass_color(),
        border=glass_border(),
        border_radius=RADIUS_CARD,
        padding=18,
        shadow=glass_shadow(soft=True),
    )


def _wide(field: ft.TextField, radius: int = RADIUS_PILL) -> ft.Container:
    """Stretch a field to the full width of its container."""
    field.expand = True
    return shadowed(ft.Row([field]), radius)


def _section(label: str, control: ft.Control) -> ft.Control:
    """A bold uppercase label with its field underneath."""
    return ft.Column(
        [form_label(label), control],
        spacing=6,
    )


def _heading(value: str, size: int = 22) -> ft.Text:
    return ft.Text(
        value,
        font_family=DISPLAY_FONT,
        size=size,
        weight=ft.FontWeight.BOLD,
        color=heading_color(),
    )


def build_reports_view(
    page: ft.Page,
    report_vm,
    on_back=None,
    default_municipality=None,
    live=None,
) -> ft.Control:
    """Build the community flood reports screen.

    When live is given, the report list subscribes to the report ViewModel
    and redraws itself whenever the shared state changes.
    """

    # ---------------------------------------------------------
    # USER INFORMATION
    # ---------------------------------------------------------

    user = report_vm._auth.current_user
    user_id = user["id"]
    is_staff = report_vm.is_staff  # staff and admin: review only, no submitting

    editing = {"report": None}

    # ---------------------------------------------------------
    # MUNICIPALITY AND BARANGAY DROPDOWNS
    # ---------------------------------------------------------

    municipality_field, municipality_box = pill_dropdown(
        [
            ft.DropdownOption(key=name, text=name)
            for name in MUNICIPALITIES
        ],
        hint="Choose a municipality",
    )

    barangay_field, barangay_box = pill_dropdown(
        [],
        hint="Choose a municipality first",
    )

    barangay_field.disabled = True

    def load_barangays(municipality, selected_barangay=None):
        """Load barangays belonging to the selected municipality."""

        municipality = (municipality or "").strip()

        barangays = BARANGAYS.get(municipality, [])

        barangay_field.options = [
            ft.DropdownOption(key=name, text=name)
            for name in barangays
        ]

        # Keep an existing barangay only if it belongs
        # to the selected municipality.
        if selected_barangay in barangays:
            barangay_field.value = selected_barangay
        else:
            barangay_field.value = None

        barangay_field.disabled = not bool(barangays)

        barangay_field.hint_text = (
            "Choose a barangay"
            if barangays
            else "Choose a municipality first"
        )

    def on_municipality_change(e):
        """Update the barangay options after municipality selection."""

        load_barangays(e.control.value)

        municipality_field.error_text = None
        barangay_field.error_text = None

        page.update()

    # Support both Flet dropdown selection event styles.
    municipality_field.on_change = on_municipality_change
    municipality_field.on_select = on_municipality_change

    # Start the form on the user's saved default municipality, if any.
    # Staff have no form, so this only matters for residents.
    if default_municipality in MUNICIPALITIES:
        municipality_field.value = default_municipality
        load_barangays(default_municipality)

    # ---------------------------------------------------------
    # FLOOD LEVEL SELECTION
    # ---------------------------------------------------------

    selected_level = {"value": None}

    level_chips: dict[str, ft.Container] = {}

    water_error = ft.Text(
        "",
        color=ft.Colors.ERROR,
        size=12,
    )

    def paint_chips():
        """Update the appearance of the selected flood-level chip."""
        for key, chip in level_chips.items():
            is_selected = selected_level["value"] == key

            chip.bgcolor = selected_chip() if is_selected else card_color()
            chip.content.color = (
                ft.Colors.WHITE if is_selected else text_color()
            )

    def pick_level(key):
        """Select a flood level."""
        selected_level["value"] = key
        water_error.value = ""

        paint_chips()
        page.update()

    for key, label in WATER_LEVEL_LABELS.items():
        level_chips[key] = ft.Container(
            content=ft.Text(
                label,
                font_family=DISPLAY_FONT,
                size=14,
                weight=ft.FontWeight.BOLD,
                color=text_color(),
            ),
            bgcolor=card_color(),
            border_radius=RADIUS_PILL,
            padding=ft.Padding.symmetric(
                horizontal=16,
                vertical=8,
            ),
            shadow=soft_shadow(),
            ink=True,
            on_click=lambda e, k=key: pick_level(k),
        )

    # ---------------------------------------------------------
    # OTHER FORM FIELDS
    # ---------------------------------------------------------

    description_field = pill_field(
        "Describe the flooding and what you observed.",
        radius=20,
        multiline=True,
        min_lines=3,
        max_lines=5,
    )

    observed_field = pill_field(
        "YYYY-MM-DD HH:MM",
        value=_now(),
    )

    form_message = ft.Text(
        "",
        color=ft.Colors.ERROR,
    )

    error_targets = {
        "municipality": municipality_field,
        "barangay": barangay_field,
        "description": description_field,
        "observed_at": observed_field,
    }

    # ---------------------------------------------------------
    # SEARCH AND FILTERS
    # ---------------------------------------------------------

    search_field = ft.TextField(
        label="Search reports",
        value=report_vm.filters.get("text") or "",
        hint_text="Search by location or description",
        prefix_icon=ft.Icons.SEARCH,
    )

    status_filter = ft.Dropdown(
        label="Status",
        value=report_vm.filters.get("status") or "",
        options=[
            ft.DropdownOption(key="", text="All statuses"),
            ft.DropdownOption(key="pending", text="Pending"),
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
        value=report_vm.filters.get("water_level") or "",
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

    # ---------------------------------------------------------
    # GENERAL HELPERS
    # ---------------------------------------------------------

    def show_message(message, color=ft.Colors.ERROR):
        form_message.value = message
        form_message.color = color
        page.update()

    def show_errors(errors):
        for key, control in error_targets.items():
            control.error_text = errors.get(key)

        water_error.value = errors.get("water_level", "")
        form_message.value = errors.get("_form", "")
        form_message.color = ft.Colors.ERROR

        page.update()

    # ---------------------------------------------------------
    # CLEAR FORM
    # ---------------------------------------------------------

    def clear_form():
        """Reset all report form fields."""
        editing["report"] = None

        municipality_field.value = (
            default_municipality
            if default_municipality in MUNICIPALITIES
            else None
        )
        municipality_field.error_text = None

        load_barangays(municipality_field.value)
        barangay_field.error_text = None

        selected_level["value"] = None
        paint_chips()

        description_field.value = ""
        observed_field.value = _now()

        for control in error_targets.values():
            control.error_text = None

        water_error.value = ""
        form_message.value = ""

        save_button.text = SUBMIT_TEXT

        page.update()

    # ---------------------------------------------------------
    # FILTER FUNCTIONS
    # ---------------------------------------------------------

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

    # ---------------------------------------------------------
    # EDIT REPORT
    # ---------------------------------------------------------

    def start_edit(report):
        """Load an existing report into the form."""
        editing["report"] = report

        municipality_field.value = report["municipality"] or None

        load_barangays(
            municipality_field.value,
            report["barangay"] or None,
        )

        selected_level["value"] = report["water_level"]
        paint_chips()

        observed_field.value = report["observed_at"]
        description_field.value = report["description"]

        for control in error_targets.values():
            control.error_text = None

        water_error.value = ""

        form_message.value = (
            "Editing report. Update the fields above."
        )
        form_message.color = ft.Colors.BLUE

        save_button.text = EDIT_TEXT

        page.update()

    # ---------------------------------------------------------
    # LOCATION AND COORDINATES
    # ---------------------------------------------------------

    def place_for(municipality, barangay):
        """Return location name and verified coordinates."""
        original = editing["report"]

        coordinates = coordinates_for(municipality, barangay)

        if coordinates is None:
            latitude, longitude = None, None
        else:
            latitude, longitude = coordinates

        location = (
            original["location_name"]
            if original is not None
            and (original["municipality"] or None) == municipality
            and (original["barangay"] or "") == barangay
            else location_label(municipality, barangay)
        )

        return location, latitude, longitude

    # ---------------------------------------------------------
    # SUBMIT AND UPDATE REPORT
    # ---------------------------------------------------------

    def save_report(e):
        """Validate and save a new or edited flood report."""
        try:
            municipality = municipality_field.value
            barangay = (barangay_field.value or "").strip()

            location, latitude, longitude = place_for(
                municipality,
                barangay,
            )

            fields = {
                "location_name": location,
                "latitude": latitude,
                "longitude": longitude,
                "water_level": selected_level["value"],
                "description": description_field.value or "",
                "observed_at": (observed_field.value or "").strip(),
                "municipality": municipality,
                "barangay": barangay,
            }

            original = editing["report"]

            if original is None:
                errors = report_vm.submit_report(**fields)
            else:
                errors = report_vm.edit_report(
                    report_id=original["id"],
                    **fields,
                )

            if errors:
                show_errors(errors)
                return

            clear_form()
            refresh_reports()

            show_message(
                "Report saved successfully!",
                ft.Colors.GREEN,
            )

        except Exception:
            logger.exception("Could not save report")
            show_message("Sorry, the report could not be saved. Please try again.")

    # ---------------------------------------------------------
    # SAVE BUTTON
    # ---------------------------------------------------------

    save_button = ft.FilledButton(
        SUBMIT_TEXT,
        on_click=save_report,
        expand=1,
        height=48,
        style=ft.ButtonStyle(
            bgcolor=primary_btn(),
            color=ft.Colors.WHITE,
            shape=ft.RoundedRectangleBorder(
                radius=RADIUS_PILL,
            ),
            text_style=ft.TextStyle(
                font_family=HEADING_FONT,
                size=16,
            ),
        ),
    )

    # ---------------------------------------------------------
    # GO BACK
    # ---------------------------------------------------------

    def go_back(e):
        if editing["report"] is None and on_back is not None:
            on_back(e)
        else:
            clear_form()

    back_button = ft.FilledButton(
        "GO BACK",
        on_click=go_back,
        expand=1,
        height=48,
        style=ft.ButtonStyle(
            bgcolor=tile_color(),
            color=text_color(),
            shape=ft.RoundedRectangleBorder(
                radius=RADIUS_PILL,
            ),
            text_style=ft.TextStyle(
                font_family=HEADING_FONT,
                size=16,
            ),
        ),
    )

    # ---------------------------------------------------------
    # DELETE AND UNDO
    # ---------------------------------------------------------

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

        show_message(
            "Previous action successfully undone.",
            ft.Colors.GREEN,
        )

    undo_button = ft.OutlinedButton(
        "Undo",
        icon=ft.Icons.UNDO,
        on_click=undo_last_action,
        disabled=not report_vm.can_undo,
    )

    # ---------------------------------------------------------
    # STAFF REVIEW
    # ---------------------------------------------------------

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
            (
                "Report status changed to "
                f"{new_status.replace('_', ' ').title()}."
            ),
            ft.Colors.GREEN,
        )

    # ---------------------------------------------------------
    # REPORT CARDS
    # ---------------------------------------------------------

    def make_report_card(report):
        report_id = report["id"]

        is_own = report["user_id"] == user_id
        owner_can_manage = is_staff or is_own

        water_label = WATER_LEVEL_LABELS.get(
            report["water_level"],
            report["water_level"],
        )

        status_label = report["status"].replace(
            "_",
            " ",
        ).title()

        card_content = [
            ft.Row(
                [
                    ft.Text(
                        report["location_name"],
                        font_family=DISPLAY_FONT,
                        size=18,
                        weight=ft.FontWeight.BOLD,
                        expand=True,
                    ),
                    ft.Text(
                        status_label,
                        font_family=DISPLAY_FONT,
                        color=accent_text(),
                        weight=ft.FontWeight.BOLD,
                    ),
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            ),
            ft.Text(
                f"{report['municipality']} · {report['barangay']}",
                font_family=SERIF_FONT,
                size=15,
            ),
            ft.Text(
                f"Water level: {water_label}",
                font_family=SERIF_FONT,
                size=15,
            ),
            ft.Text(
                f"Observed: {report['observed_at']}",
                font_family=SERIF_FONT,
                size=15,
            ),
            ft.Text(
                report["description"],
                font_family=SERIF_FONT,
                size=15,
            ),
        ]

        action_buttons = []

        # Only residents edit, and only their own reports (staff have no form).
        if is_own and not is_staff:
            action_buttons.append(
                ft.OutlinedButton(
                    "Edit",
                    icon=ft.Icons.EDIT,
                    on_click=lambda e, r=report: start_edit(r),
                )
            )

        if owner_can_manage:
            action_buttons.append(
                ft.OutlinedButton(
                    "Delete",
                    icon=ft.Icons.DELETE,
                    on_click=lambda e, rid=report_id: (
                        delete_report(rid)
                    ),
                )
            )

        if is_staff:
            for next_status in report_vm.allowed_next_statuses(
                report_id
            ):
                action_buttons.append(
                    ft.OutlinedButton(
                        next_status.replace("_", " ").title(),
                        on_click=lambda e, rid=report_id, s=next_status: (
                            review_report(rid, s)
                        ),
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

        return _panel(
            ft.Column(
                card_content,
                spacing=6,
            )
        )

    # ---------------------------------------------------------
    # REFRESH REPORT LIST
    # ---------------------------------------------------------

    def refresh_reports():
        # The shared state also notifies on logout; nothing to draw then.
        if not report_vm._auth.is_logged_in:
            return

        reports = report_vm.reports

        report_list.controls.clear()

        undo_button.disabled = not report_vm.can_undo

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
                                font_family=DISPLAY_FONT,
                                size=16,
                                weight=ft.FontWeight.BOLD,
                            ),
                            ft.Text(
                                "Adjust your filters."
                                if is_staff
                                else "Submit a report or adjust your filters.",
                                font_family=SERIF_FONT,
                            ),
                        ],
                        horizontal_alignment=(
                            ft.CrossAxisAlignment.CENTER
                        ),
                        spacing=8,
                    ),
                    padding=30,
                    alignment=ft.Alignment.CENTER,
                )
            )
        else:
            report_list.controls.extend(
                make_report_card(report)
                for report in reports
            )

        page.update()

    # ---------------------------------------------------------
    # FORM LAYOUT (residents only)
    # ---------------------------------------------------------

    form_section = ft.Column(
        [
            _section(
                "Municipality",
                municipality_box,
            ),
            _section(
                "Barangay",
                barangay_box,
            ),
            ft.Column(
                [
                    form_label("Level of flood:"),
                    ft.Row(
                        list(level_chips.values()),
                        wrap=True,
                        spacing=10,
                        run_spacing=10,
                    ),
                    water_error,
                ],
                spacing=6,
            ),
            _section(
                "Description",
                _wide(description_field, 20),
            ),
            _section(
                "Time observed",
                _wide(observed_field),
            ),
            form_message,
            ft.Row(
                [
                    back_button,
                    save_button,
                ],
                spacing=16,
            ),
        ],
        spacing=14,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
    )

    # ---------------------------------------------------------
    # FILTERS CARD
    # ---------------------------------------------------------

    filters_card = _panel(
        ft.Column(
            [
                _heading("Search and Filter Reports", 18),
                search_field,
                ft.Row(
                    [
                        status_filter,
                        water_filter,
                    ],
                    spacing=10,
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
        )
    )

    # ---------------------------------------------------------
    # UNDO ROW
    # ---------------------------------------------------------

    undo_row = ft.Row(
        [
            ft.Text(
                "Undo your last delete or review action.",
                size=12,
                color=ft.Colors.ON_SURFACE_VARIANT,
                expand=True,
            ),
            undo_button,
        ],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
    )

    # ---------------------------------------------------------
    # REPORT LIST HEADER (no manual refresh button: the list is live)
    # ---------------------------------------------------------

    list_header = ft.Row(
        [
            ft.Container(
                content=_heading("Reported Incidents"),
                expand=True,
            ),
        ],
    )

    # ---------------------------------------------------------
    # INITIALIZE REPORTS
    # ---------------------------------------------------------

    refresh_reports()

    # Redraw the list whenever the shared report state changes. The app drops
    # this subscription before it redraws the page.
    if live:
        live.bind(report_vm, refresh_reports)

    # ---------------------------------------------------------
    # FINAL SCREEN
    # ---------------------------------------------------------

    top = [
        ft.Row(
            [build_header_logo()],
            alignment=ft.MainAxisAlignment.CENTER,
        ),
        ft.Container(height=4),
    ]

    if is_staff:
        # Staff and admin review reports; residents are the ones who report.
        top.append(
            ft.Text(
                "Residents submit flood reports. Use the review queue on "
                "Home to verify or reject them.",
                font_family=SERIF_FONT,
                size=14,
                color=text_color(),
            )
        )
    else:
        top.extend([form_section, ft.Container(height=8)])

    return ft.Column(
        [
            *top,
            filters_card,
            undo_row,
            list_header,
            report_list,
        ],
        spacing=14,
        expand=True,
        scroll=ft.ScrollMode.AUTO,
        horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
    )