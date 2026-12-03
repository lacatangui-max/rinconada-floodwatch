
"""Interactive map showing community-reported flood incidents."""

import flet as ft
import flet_map as ftm


def build_maps_view(page: ft.Page, report_vm) -> ft.Control:
    """Build the flood monitoring map using reports from ReportViewModel."""

    reports = report_vm.reports
    markers = []

    for report in reports:
        try:
            latitude = float(report["latitude"])
            longitude = float(report["longitude"])

            if not (-90 <= latitude <= 90 and -180 <= longitude <= 180):
                continue

            location = report["location_name"] or "Unknown location"
            water_level = report["water_level"] or "Not specified"
            description = report["description"] or "No description provided."
            status = report["status"] or "submitted"
            observed_at = report["observed_at"] or "Unknown date"

            def show_report_details(
                e,
                location=location,
                water_level=water_level,
                description=description,
                status=status,
                observed_at=observed_at,
            ):
                page.show_dialog(
                    ft.SnackBar(
                        content=ft.Text(
                            f"{location} | Water level: {water_level} | "
                            f"Status: {status} | Observed: {observed_at} | "
                            f"{description}"
                        )
                    )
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
                        on_click=show_report_details,
                    ),
                    width=40,
                    height=40,
                )
            )

        except (TypeError, ValueError, KeyError):
            continue

    map_control = ftm.Map(
        expand=True,
        initial_center=ftm.MapLatitudeLongitude(
            latitude=13.40,
            longitude=123.37,
        ),
        initial_zoom=11,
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

    if not markers:
        report_message = "No flood reports with valid coordinates yet."
    else:
        report_message = f"{len(markers)} flood report(s) displayed on the map."

    return ft.Column(
        [
            ft.Text(
                "Flood Monitoring Map",
                size=24,
                weight=ft.FontWeight.BOLD,
            ),
            ft.Text(
                "Community-reported flood observations in Rinconada."
            ),
            ft.Text(report_message),
            ft.Container(
                content=map_control,
                expand=True,
                border=ft.Border.all(1, ft.Colors.OUTLINE),
                border_radius=8,
                clip_behavior=ft.ClipBehavior.HARD_EDGE,
            ),
        ],
        expand=True,
        spacing=10,
    )
