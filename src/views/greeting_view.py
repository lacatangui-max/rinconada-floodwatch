"""Greeting screen shown after every sign-in: floating bubbles and soft clouds."""

import asyncio
from datetime import datetime

import flet as ft

from theme import (
    BODY_FONT,
    HEADING_FONT,
    LOGO_BLUE,
    LOGO_FONT,
    SERIF_FONT,
    SPLASH_BTN,
    SPLASH_NAVY,
)
from views.components import build_logo

WHITE = ft.Colors.WHITE
DRIFT_SECONDS = 2.8  # how long each bubble / cloud movement takes


def _time_greeting() -> str:
    hour = datetime.now().hour
    if hour < 12:
        return "Good morning,"
    if hour < 18:
        return "Good afternoon,"
    return "Good evening,"


def _drifter(content: ft.Control, x: float, y: float, seconds: float) -> ft.Container:
    """A control that can glide between two offsets (see _animate)."""
    return ft.Container(
        content=content,
        offset=ft.Offset(0, 0),
        animate_offset=ft.Animation(int(seconds * 1000), ft.AnimationCurve.EASE_IN_OUT),
    )


def _placed(control: ft.Control, x: float, y: float) -> ft.Container:
    """Place a control at a fraction of the screen (-1..1), so it scales with the window."""
    return ft.Container(content=control, alignment=ft.Alignment(x, y), expand=True)


def _bubble(size: int, opacity: float = 0.45) -> ft.Container:
    return ft.Container(
        width=size,
        height=size,
        border_radius=size,
        bgcolor=ft.Colors.with_opacity(opacity * 0.5, WHITE),
        border=ft.Border.all(1.5, ft.Colors.with_opacity(opacity + 0.2, WHITE)),
    )


def _cloud(size: int, opacity: float) -> ft.Icon:
    return ft.Icon(ft.Icons.CLOUD, size=size, color=ft.Colors.with_opacity(opacity, WHITE))


def _feature_pill(icon, text: str) -> ft.Container:
    return ft.Container(
        content=ft.Row(
            [
                ft.Icon(icon, size=16, color=LOGO_BLUE),
                ft.Text(text, font_family=BODY_FONT, size=13, color=SPLASH_NAVY),
            ],
            spacing=6,
            tight=True,
        ),
        bgcolor=ft.Colors.with_opacity(0.7, WHITE),
        border_radius=30,
        padding=ft.Padding.symmetric(horizontal=12, vertical=7),
        shadow=ft.BoxShadow(
            blur_radius=10,
            color=ft.Colors.with_opacity(0.12, SPLASH_NAVY),
            offset=ft.Offset(0, 3),
        ),
    )


async def _animate(page, moves, pulse, alive):
    """Glide the bubbles and clouds back and forth and pulse the START button.

    Stops when the screen is left (alive["on"] is False) or when the controls
    are no longer on the page. The screen looks complete even if this never runs.
    """
    await asyncio.sleep(0.4)  # let the screen mount first
    flip = False
    failures = 0
    while alive["on"]:
        flip = not flip
        try:
            for control, offset_a, offset_b in moves:
                control.offset = offset_a if flip else offset_b
                control.update()
            pulse.scale = 1.06 if flip else 1.0
            pulse.update()
            failures = 0
        except Exception:  # noqa: BLE001 - control removed or not mounted yet
            failures += 1
            if failures >= 3:
                return
        await asyncio.sleep(DRIFT_SECONDS)


def build_greeting_view(first_name: str, on_start, page: ft.Page | None = None) -> ft.Control:
    """Return the greeting screen.

    on_start is called when START is pressed. Pass `page` to switch on the
    floating bubbles and the pulsing button.
    """
    alive = {"on": True}

    def handle_start(e):
        alive["on"] = False
        on_start()

    # ----- moving background pieces -----
    bubble_a = _drifter(_bubble(54), 0, 0, DRIFT_SECONDS)
    bubble_b = _drifter(_bubble(30), 0, 0, DRIFT_SECONDS)
    bubble_c = _drifter(_bubble(74, 0.35), 0, 0, DRIFT_SECONDS)
    bubble_d = _drifter(_bubble(22), 0, 0, DRIFT_SECONDS)
    bubble_e = _drifter(_bubble(40, 0.35), 0, 0, DRIFT_SECONDS)
    cloud_a = _drifter(_cloud(120, 0.55), 0, 0, DRIFT_SECONDS * 2)
    cloud_b = _drifter(_cloud(84, 0.4), 0, 0, DRIFT_SECONDS * 2)

    moves = [
        (bubble_a, ft.Offset(0, 0), ft.Offset(0.15, -0.6)),
        (bubble_b, ft.Offset(0, 0), ft.Offset(-0.3, -0.9)),
        (bubble_c, ft.Offset(0, 0), ft.Offset(0.1, -0.35)),
        (bubble_d, ft.Offset(0, 0), ft.Offset(0.4, -1.2)),
        (bubble_e, ft.Offset(0, 0), ft.Offset(-0.2, -0.7)),
        (cloud_a, ft.Offset(0, 0), ft.Offset(0.18, 0)),
        (cloud_b, ft.Offset(0, 0), ft.Offset(-0.22, 0)),
    ]

    # ----- greeting card -----
    card = ft.Container(
        width=420,
        padding=ft.Padding.symmetric(horizontal=28, vertical=26),
        bgcolor=ft.Colors.with_opacity(0.72, WHITE),
        border=ft.Border.all(1.5, ft.Colors.with_opacity(0.9, WHITE)),
        border_radius=40,
        shadow=ft.BoxShadow(
            blur_radius=40,
            color=ft.Colors.with_opacity(0.18, SPLASH_NAVY),
            offset=ft.Offset(0, 14),
        ),
        content=ft.Column(
            [
                ft.Row(
                    [
                        ft.Icon(ft.Icons.WATER_DROP, size=20, color="#6F86E8"),
                        ft.Text(
                            _time_greeting(),
                            font_family=SERIF_FONT,
                            size=22,
                            color=SPLASH_NAVY,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=8,
                ),
                ft.Text(
                    first_name,
                    font_family=LOGO_FONT,
                    size=60,
                    color=LOGO_BLUE,
                    text_align=ft.TextAlign.CENTER,
                    style=ft.TextStyle(
                        shadow=ft.BoxShadow(
                            blur_radius=6,
                            color=ft.Colors.with_opacity(0.3, SPLASH_NAVY),
                            offset=ft.Offset(2, 4),
                        )
                    ),
                ),
                ft.Text(
                    "Welcome to Rinconada Flood Watch!",
                    font_family=SERIF_FONT,
                    size=19,
                    color=SPLASH_NAVY,
                    text_align=ft.TextAlign.CENTER,
                ),
                ft.Text(
                    "Stay informed. Stay safe. Together we watch the waters.",
                    font_family=BODY_FONT,
                    size=13,
                    color=ft.Colors.with_opacity(0.7, SPLASH_NAVY),
                    text_align=ft.TextAlign.CENTER,
                ),
            ],
            spacing=6,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        ),
    )

    pills = ft.Row(
        [
            _feature_pill(ft.Icons.EDIT_NOTE, "Report floods"),
            _feature_pill(ft.Icons.MAP, "See the map"),
            _feature_pill(ft.Icons.CAMPAIGN, "Read advisories"),
        ],
        alignment=ft.MainAxisAlignment.CENTER,
        wrap=True,
        spacing=8,
        run_spacing=8,
    )

    # The START button gently grows and shrinks to invite a tap.
    start_button = ft.FilledButton(
        "START",
        icon=ft.Icons.WATER_DROP,
        on_click=handle_start,
        style=ft.ButtonStyle(
            bgcolor=SPLASH_BTN,
            color=WHITE,
            shape=ft.RoundedRectangleBorder(radius=30),
            padding=ft.Padding.symmetric(horizontal=64, vertical=18),
            text_style=ft.TextStyle(font_family=HEADING_FONT, size=22),
            elevation=8,
            shadow_color=ft.Colors.with_opacity(0.5, SPLASH_BTN),
        ),
    )
    pulse = ft.Container(
        content=start_button,
        scale=1.0,
        animate_scale=ft.Animation(int(DRIFT_SECONDS * 1000), ft.AnimationCurve.EASE_IN_OUT),
    )

    content = ft.Container(
        expand=True,
        alignment=ft.Alignment.CENTER,
        padding=ft.Padding(left=20, top=20, right=20, bottom=10),
        content=ft.Column(
            [
                build_logo(text_color=SPLASH_NAVY),
                ft.Container(height=10),
                card,
                pills,
                ft.Container(height=6),
                pulse,
            ],
            spacing=18,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            scroll=ft.ScrollMode.AUTO,
            alignment=ft.MainAxisAlignment.CENTER,
        ),
    )

    screen = ft.Stack(
        [
            # soft clouds and bubbles in the sky
            _placed(cloud_a, -0.85, -0.75),
            _placed(cloud_b, 0.9, -0.45),
            _placed(bubble_a, -0.75, 0.15),
            _placed(bubble_b, -0.9, 0.55),
            _placed(bubble_c, 0.8, 0.2),
            _placed(bubble_d, 0.65, 0.6),
            _placed(bubble_e, 0.35, -0.85),
            content,
        ],
        expand=True,
    )

    if page is not None:
        page.run_task(_animate, page, moves, pulse, alive)

    return screen