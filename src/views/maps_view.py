"""Interactive map showing community-reported flood incidents."""

import flet as ft
import flet_map as ftm

from theme import (
    DISPLAY_FONT,
    RADIUS_GLASS,
    RADIUS_PILL,
    SERIF_FONT,
    glass_border,
    glass_color,
    glass_shadow,
    heading_color,
    text_color,
)
from views.components import build_header_logo

# Rinconada overview and the zoom level used when opening a report.
DEFAULT_CENTER = ftm.MapLatitudeLongitude(
    latitude=13.40,
    longitude=123.37,
)
DEFAULT_ZOOM = 11
PIN_ZOOM = 14


def build_maps_view(page: ft.Page, report_vm) -> ft.Control:
    """Build the flood monitoring map using reports from ReportViewModel."""

    reports = report_vm.reports
    markers = []

    async def zoom_to_report(
        e,
        latitude,
        longitude,
        location,
        water_level,
        description,
        status,
        observed_at,
    ):
        """Zoom to a selected report and display its details."""

        await map_control.move_to(
            destination=ftm.MapLatitudeLongitude(
                latitude=latitude,
                longitude=longitude,
            ),
            zoom=PIN_ZOOM,
        )

        page.show_dialog(
            ft.SnackBar(
                content=ft.Text(
                    f"{location} | Water level: {water_level} | "
                    f"Status: {status} | Observed: {observed_at} | "
                    f"{description}"
                )
            )
        )

    async def reset_view(e):
        """Return to the default Rinconada map view."""

        await map_control.move_to(
            destination=DEFAULT_CENTER,
            zoom=DEFAULT_ZOOM,
        )

    # Create markers only for reports with valid coordinates.
    for report in reports:
        try:
            raw_latitude = report["latitude"]
            raw_longitude = report["longitude"]

            # Reports without coordinates must not appear on the map.
            if raw_latitude in (None, "") or raw_longitude in (None, ""):
                continue

            latitude = float(raw_latitude)
            longitude = float(raw_longitude)

            # Reject coordinates outside valid geographic ranges.
            if not (
                -90 <= latitude <= 90
                and -180 <= longitude <= 180
            ):
                continue

            location = report["location_name"] or "Unknown location"
            water_level = report["water_level"] or "Not specified"
            description = (
                report["description"] or "No description provided."
            )
            status = report["status"] or "Submitted"
            observed_at = report["observed_at"] or "Unknown date"

            async def on_pin_click(
                e,
                latitude=latitude,
                longitude=longitude,
                location=location,
                water_level=water_level,
                description=description,
                status=status,
                observed_at=observed_at,
            ):
                """Handle clicks on individual flood-report markers."""

                await zoom_to_report(
                    e,
                    latitude,
                    longitude,
                    location,
                    water_level,
                    description,
                    status,
                    observed_at,
                )

            markers.append(
                ftm.Marker(
                    coordinates=ftm.MapLatitudeLongitude(
                        latitude=latitude,
                        longitude=longitude,
                    ),
                    content=ft.IconButton(
                        icon=ft.Icons.LOCATION_ON,
                        icon_color=ft.Colors.RED,
                        icon_size=32,
                        tooltip=location,
                        on_click=on_pin_click,
                    ),
                    width=40,
                    height=40,
                )
            )

        except (TypeError, ValueError, KeyError):
            # Ignore reports with missing or invalid coordinate data.
            continue

    # Build the map.
    map_control = ftm.Map(
        expand=True,
        initial_center=DEFAULT_CENTER,
        initial_zoom=DEFAULT_ZOOM,
        layers=[
            ftm.TileLayer(
                url_template=(
                    "https://tile.openstreetmap.org/{z}/{x}/{y}.png"
                ),
                user_agent_package_name="rinconada-floodwatch/0.1.0",
            ),
            ftm.MarkerLayer(markers=markers),
            ftm.SimpleAttribution(
                text="© OpenStreetMap contributors"
            ),
        ],
    )

    # Display the appropriate report status.
    if markers:
        report_message = (
            f"{len(markers)} flood report(s) displayed on the map. "
            "Tap a pin to zoom in."
        )
    else:
        report_message = (
            "No flood reports with valid coordinates yet."
        )

    # A frosted-glass strip with the report count and the Show all button.
    status_strip = ft.Container(
        content=ft.Row(
            [
                ft.Text(
                    report_message,
                    font_family=SERIF_FONT,
                    color=text_color(),
                    expand=True,
                ),
                ft.OutlinedButton(
                    "Show all",
                    icon=ft.Icons.ZOOM_OUT_MAP,
                    on_click=reset_view,
                ),
            ],
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        bgcolor=glass_color(),
        border=glass_border(),
        border_radius=RADIUS_PILL,
        padding=ft.Padding.symmetric(horizontal=18, vertical=8),
        shadow=glass_shadow(soft=True),
    )

    # The map sits in a rounded glass frame.
    map_frame = ft.Container(
        content=map_control,
        expand=True,
        border=glass_border(),
        border_radius=RADIUS_GLASS,
        clip_behavior=ft.ClipBehavior.HARD_EDGE,
        shadow=glass_shadow(),
    )

    return ft.Column(
        [
            build_header_logo(),
            ft.Text(
                "Flood Monitoring Map",
                font_family=DISPLAY_FONT,
                size=24,
                weight=ft.FontWeight.BOLD,
                color=heading_color(),
            ),
            ft.Text(
                "Community-reported flood observations in Rinconada.",
                font_family=SERIF_FONT,
                color=text_color(),
            ),
            status_strip,
            map_frame,
        ],
        expand=True,
        spacing=10,
    )