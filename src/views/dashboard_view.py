"""Dashboard view: advisory card, report totals, water levels, latest report."""

import flet as ft

from constants import WATER_LEVEL_LABELS
from theme import (
    CHIP_COMMUNITY,
    CHIP_LEVEL,
    CHIP_LEVEL_TEXT,
    CHIP_VERIFIED,
    DISPLAY_FONT,
    HEADING_FONT,
    LOGO_RED,
    RADIUS_CARD,
    RADIUS_GLASS,
    RADIUS_PILL,
    SERIF_FONT,
    STAT_BLUE,
    STAT_RED,
    accent_text,
    glass_border,
    glass_color,
    glass_shadow,
    link_color,
    logo_blue,
    logo_flood,
    primary_btn,
    stat_green,
    text_color,
    tile_color,
)
from viewmodels.formatting import time_ago
from views.components import logo_text


def _chip(text: str, bgcolor: str, color=ft.Colors.BLACK) -> ft.Container:
    """A small rounded label."""
    return ft.Container(
        content=ft.Text(text, font_family=SERIF_FONT, size=13, color=color),
        bgcolor=bgcolor,
        border_radius=RADIUS_PILL,
        padding=ft.Padding.symmetric(horizontal=12, vertical=4),
    )


def _stat_tile(
    value, label, number_color, label_color, on_click=None
) -> ft.Control:
    """One of the three number tiles (frosted glass)."""
    return ft.Container(
        expand=True,
        bgcolor=glass_color(0.8),
        border=glass_border(),
        border_radius=RADIUS_CARD,
        padding=ft.Padding.symmetric(vertical=12),
        shadow=glass_shadow(soft=True),
        ink=True,
        on_click=on_click,
        content=ft.Column(
            controls=[
                ft.Text(
                    str(value),
                    font_family=DISPLAY_FONT,
                    size=32,
                    color=number_color,
                ),
                ft.Text(
                    label,
                    font_family=DISPLAY_FONT,
                    size=14,
                    color=label_color,
                ),
            ],
            spacing=0,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )


def _card(content: ft.Control, on_click=None) -> ft.Container:
    """A frosted-glass card (translucent white, or navy in dark mode)."""
    return ft.Container(
        content=content,
        bgcolor=glass_color(),
        border=glass_border(),
        border_radius=RADIUS_GLASS,
        padding=20,
        shadow=glass_shadow(),
        on_click=on_click,
    )


def _level_row(label: str, count: int, biggest: int) -> ft.Control:
    """One 'Ankle ======' line in Reports by level (bar only, as designed)."""
    return ft.Row(
        controls=[
            ft.Text(label, font_family=SERIF_FONT, size=15, width=96),
            ft.ProgressBar(
                value=count / biggest if biggest else 0,
                color=link_color(),
                bgcolor=ft.Colors.TRANSPARENT,
                bar_height=6,
                expand=True,
            ),
        ],
        spacing=8,
    )


def _levels_table(level_counts: dict) -> ft.Control:
    """Fallback and accessible view: a plain table of counts per level."""
    return ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text("Water level")),
            ft.DataColumn(ft.Text("Reports"), numeric=True),
        ],
        rows=[
            ft.DataRow(
                cells=[
                    ft.DataCell(ft.Text(label)),
                    ft.DataCell(ft.Text(str(level_counts.get(key, 0)))),
                ]
            )
            for key, label in WATER_LEVEL_LABELS.items()
        ],
    )


def _levels_visual(level_counts: dict) -> ft.Control:
    """A bar chart of reports per water level (a table if charts fail)."""
    try:
        import flet_charts as fch

        biggest = max(level_counts.values(), default=0)
        groups = []
        labels = []
        for i, (key, label) in enumerate(WATER_LEVEL_LABELS.items()):
            count = level_counts.get(key, 0)
            groups.append(
                fch.BarChartGroup(
                    x=i,
                    rods=[
                        fch.BarChartRod(
                            from_y=0,
                            to_y=count,
                            width=28,
                            color=link_color(),
                            border_radius=6,
                            tooltip=f"{label}: {count}",
                        )
                    ],
                )
            )
            labels.append(
                fch.ChartAxisLabel(
                    value=i,
                    label=ft.Text(
                        f"{label}\n{count}",
                        size=11,
                        font_family=SERIF_FONT,
                        color=text_color(),
                        text_align=ft.TextAlign.CENTER,
                    ),
                )
            )
        return fch.BarChart(
            groups=groups,
            bottom_axis=fch.ChartAxis(labels=labels, label_size=48),
            min_y=0,
            max_y=max(biggest, 1) * 1.2,
            height=220,
        )
    except (ImportError, AttributeError, TypeError):
        return _levels_table(level_counts)


def _latest_card(report) -> ft.Control:
    """The most recent report with its full details, or a note when none."""
    if report is None:
        return _card(
            ft.Text(
                "No reports yet. Be the first to report a flood.",
                font_family=SERIF_FONT,
                size=16,
            )
        )

    verified = report["status"] == "verified"
    municipality = report["municipality"] or ""
    barangay = report["barangay"] or ""
    place = ", ".join(part for part in (barangay, municipality) if part) or (
        report["location_name"]
    )
    level_text = WATER_LEVEL_LABELS.get(
        report["water_level"], report["water_level"]
    )
    status_text = str(report["status"]).replace("_", " ").title()

    def detail(label: str, value: str) -> ft.Control:
        return ft.Text(f"{label}: {value}", font_family=SERIF_FONT, size=15)

    return _card(
        ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text(
                            place,
                            font_family=DISPLAY_FONT,
                            size=18,
                            weight=ft.FontWeight.BOLD,
                            expand=True,
                        ),
                        ft.Text(
                            status_text,
                            font_family=DISPLAY_FONT,
                            size=14,
                            weight=ft.FontWeight.BOLD,
                            color=accent_text(),
                        ),
                    ],
                    vertical_alignment=ft.CrossAxisAlignment.START,
                ),
                detail("Municipality", municipality or "-"),
                detail("Barangay", barangay or "-"),
                detail("Water level", level_text),
                detail(
                    "Observed",
                    f"{report['observed_at']} ({time_ago(report['observed_at'])})",
                ),
                ft.Text(
                    report["description"],
                    font_family=SERIF_FONT,
                    size=16,
                ),
                ft.Row(
                    controls=[
                        _chip(
                            "Verified" if verified else "Community report",
                            CHIP_VERIFIED if verified else CHIP_COMMUNITY,
                        ),
                        _chip(
                            f"Reported level: {level_text}",
                            CHIP_LEVEL,
                            CHIP_LEVEL_TEXT,
                        ),
                    ],
                    wrap=True,
                    spacing=8,
                    run_spacing=8,
                ),
            ],
            spacing=8,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        )
    )


def build_dashboard_view(
    auth_vm, report_vm, on_advisories, on_report, on_hotlines, live=None
) -> ft.Control:
    """Build the Home screen.

    on_advisories opens the Advisories screen, on_report opens the Reports
    tab, and on_hotlines shows the hotline numbers. When live is given, the
    counts, the chart and the latest report subscribe to the report
    ViewModel and redraw themselves whenever the shared state changes.
    """
    user = auth_vm.current_user
    first_name = (user["full_name"] or user["username"]).split()[0]

    header = ft.Row(
        controls=[
            logo_text("Rinconada", 26, logo_blue()),
            logo_text("Flood", 22, logo_flood()),
            logo_text("Watch", 22, LOGO_RED),
        ],
        alignment=ft.MainAxisAlignment.CENTER,
        spacing=8,
        wrap=True,
    )

    alert_card = _card(
        ft.Column(
            controls=[
                ft.Row([_chip("COMMUNITY ADVISORIES", CHIP_LEVEL, CHIP_LEVEL_TEXT)]),
                ft.Text(
                    "Latest advisories",
                    font_family=DISPLAY_FONT,
                    size=32,
                ),
                ft.Text(
                    "Tap to read what staff have posted.",
                    font_family=SERIF_FONT,
                    size=15,
                ),
            ],
            spacing=8,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
        on_click=on_advisories,
    )

    def open_reports(status):
        """Open the Reports tab, showing all reports or one status."""

        def handler(e):
            report_vm.clear_filters()
            if status:
                report_vm.set_filter(status=status)
            on_report(e)

        return handler

    def build_stats() -> ft.Control:
        """Return the three count tiles from the current shared state."""
        counts = report_vm.count_by_status
        verified = counts.get("verified", 0)
        pending = counts.get("submitted", 0) + counts.get("under_review", 0)
        return ft.Row(
            controls=[
                _stat_tile(
                    report_vm.total_reports,
                    "Reports",
                    STAT_RED,
                    STAT_RED,
                    on_click=open_reports(None),
                ),
                _stat_tile(
                    verified,
                    "Verified",
                    stat_green(),
                    stat_green(),
                    on_click=open_reports("verified"),
                ),
                _stat_tile(
                    pending,
                    "Pending",
                    STAT_BLUE,
                    link_color(),
                    on_click=open_reports("pending"),
                ),
            ],
            spacing=12,
        )

    def build_levels_card() -> ft.Control:
        """Return the reports-by-level card from the current shared state."""
        return _card(
            ft.Column(
                controls=[
                    ft.Text(
                        "Reports by level", font_family=DISPLAY_FONT, size=20
                    ),
                    _levels_visual(report_vm.count_by_water_level),
                ],
                spacing=6,
            )
        )

    # Containers hold the live parts, so only their content is swapped when
    # the shared state changes.
    stats_box = ft.Container(content=build_stats())
    levels_box = ft.Container(content=build_levels_card())
    latest_box = ft.Container(content=_latest_card(report_vm.latest_report))

    def refresh_counts():
        """Redraw the live parts of Home after the shared state changed."""
        # The shared state also notifies on logout; nothing to draw then.
        if not auth_vm.is_logged_in:
            return
        stats_box.content = build_stats()
        levels_box.content = build_levels_card()
        latest_box.content = _latest_card(report_vm.latest_report)
        stats_box.update()
        levels_box.update()
        latest_box.update()

    buttons = ft.Row(
        controls=[
            ft.FilledButton(
                "+ REPORT FLOOD",
                on_click=on_report,
                expand=3,
                height=48,
                style=ft.ButtonStyle(
                    bgcolor=primary_btn(),
                    color=ft.Colors.WHITE,
                    shape=ft.RoundedRectangleBorder(radius=RADIUS_PILL),
                    text_style=ft.TextStyle(font_family=HEADING_FONT, size=16),
                ),
            ),
            ft.FilledButton(
                "Hotlines",
                on_click=on_hotlines,
                expand=2,
                height=48,
                style=ft.ButtonStyle(
                    bgcolor=tile_color(),
                    color=text_color(),
                    shape=ft.RoundedRectangleBorder(radius=RADIUS_PILL),
                    text_style=ft.TextStyle(font_family=HEADING_FONT, size=16),
                ),
            ),
        ],
        spacing=12,
    )

    # Opens the Reports tab, where the whole list of reports is shown.
    view_reports_button = ft.FilledButton(
        "View Reports",
        on_click=open_reports(None),
        height=48,
        style=ft.ButtonStyle(
            bgcolor=tile_color(),
            color=text_color(),
            shape=ft.RoundedRectangleBorder(radius=RADIUS_PILL),
            text_style=ft.TextStyle(font_family=HEADING_FONT, size=16),
        ),
    )

    # Redraw the counts, chart and latest report whenever the shared report
    # state changes. The app drops this subscription before it redraws.
    if live:
        live.bind(report_vm, refresh_counts)

    # No gradient of its own: the shared sky background (with clouds and
    # bubbles) shows through behind the glass cards.
    return ft.Container(
        expand=True,
        padding=20,
        content=ft.Column(
            controls=[
                header,
                ft.Text(
                    f"Hi, {first_name}  \u00b7  {user['barangay']} Zone",
                    font_family=SERIF_FONT,
                    size=17,
                ),
                alert_card,
                stats_box,
                buttons,
                levels_box,
                ft.Text("Recent reports", font_family=DISPLAY_FONT, size=20),
                latest_box,
                view_reports_button,
            ],
            spacing=16,
            scroll=ft.ScrollMode.AUTO,
            expand=True,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
    )