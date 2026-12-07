"""Splash screen: a flat illustration of rain and rising flood water, with no photos.

Clouds and rain at the top, layered foamy waves at the bottom. Clouds,
raindrops, waves and the button move gently when `page` is given, and stop
when the screen is left.
"""

import asyncio

import flet as ft
import flet.canvas as cv

from theme import (
    LOGO_FONT,
    SPLASH_BTN,
    SPLASH_NAVY,
)
from views.components import build_welcome_logo

WHITE = ft.Colors.WHITE
DRIFT_SECONDS = 3.2  # how long each cloud, drop and wave movement takes
BUTTON_LIFT = 170  # how far the button sits above the bottom edge (just above the waves)


def logo_size_for(width: float | None) -> int:
    """Largest logo size (in steps of 4) whose 'Rinconada' fits the window width."""
    if not width:
        return 78
    fit = int((width - 50) / 7.4) // 4 * 4
    return max(32, min(78, fit))


def _icon(icon, size: int, color: str, opacity: float = 1.0) -> ft.Icon:
    return ft.Icon(icon, size=size, color=ft.Colors.with_opacity(opacity, color))


def _drifter(content: ft.Control, seconds: float = DRIFT_SECONDS) -> ft.Container:
    """A control that can glide between two offsets (see _animate)."""
    return ft.Container(
        content=content,
        offset=ft.Offset(0, 0),
        animate_offset=ft.Animation(int(seconds * 1000), ft.AnimationCurve.EASE_IN_OUT),
    )


def _placed(control: ft.Control, x: float, y: float, bottom: int = 0) -> ft.Container:
    """Place a control at a fraction of the screen (-1..1), so it scales with the window."""
    return ft.Container(
        content=control,
        alignment=ft.Alignment(x, y),
        padding=ft.Padding(left=0, top=0, right=0, bottom=bottom),
        expand=True,
    )


def _wave(
    height: int,
    color: str,
    opacity: float,
    amplitude: int,
    length: int,
    phase: int = 0,
) -> ft.Container:
    """One layer of water: a full-width band with a wavy top edge and a foam line.

    The wave is drawn on a canvas and redrawn whenever the window is resized,
    so it always spans the full width.
    """
    fill = ft.Paint(
        color=ft.Colors.with_opacity(opacity, color),
        style=ft.PaintingStyle.FILL,
    )
    foam = ft.Paint(
        color=ft.Colors.with_opacity(0.7, WHITE),
        style=ft.PaintingStyle.STROKE,
        stroke_width=3,
    )
    canvas = cv.Canvas(shapes=[], expand=True)

    def redraw(e):
        width = getattr(e, "width", None)
        if width is None:  # newer Flet reports the size as one object
            width = e.size.width
        mid = amplitude  # crests peak at y=0, troughs dip to y=2*amplitude
        start = -length + phase
        x = start
        crest = [cv.Path.MoveTo(x, mid)]
        while x < width + length:
            crest.append(
                cv.Path.QuadraticTo(x + length / 4, mid - 2 * amplitude, x + length / 2, mid)
            )
            crest.append(
                cv.Path.QuadraticTo(
                    x + 3 * length / 4, mid + 2 * amplitude, x + length, mid
                )
            )
            x += length
        body = crest + [
            cv.Path.LineTo(x, height),
            cv.Path.LineTo(start, height),
            cv.Path.Close(),
        ]
        canvas.shapes = [cv.Path(body, paint=fill), cv.Path(crest, paint=foam)]
        canvas.update()

    canvas.on_resize = redraw
    return _drifter(canvas)


async def _animate(moves, pulse, alive):
    """Glide the clouds, raindrops and waves back and forth.

    Stops when the screen is left (alive["on"] is False) or when the controls
    are no longer on the page. The scene looks complete even if this never runs.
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
            pulse.scale = 1.06 if flip else 1.0  # the button gently breathes
            pulse.update()
            failures = 0
        except Exception:  # noqa: BLE001 - control removed or not mounted yet
            failures += 1
            if failures >= 3:
                return
        await asyncio.sleep(DRIFT_SECONDS)


def build_splash_view(
    on_start, page_width: float | None = None, page: ft.Page | None = None
) -> ft.Control:
    """Return the splash screen.

    on_start is called when Start Now is pressed. page_width picks a smaller
    logo on narrow windows. Pass `page` to switch on the gentle movement.
    """
    alive = {"on": True}

    def handle_start(e):
        alive["on"] = False
        on_start()

    narrow = bool(page_width) and page_width < 520
    logo_size = logo_size_for(page_width)
    button_text = 22 if narrow else 28

    # ----- moving pieces -----
    cloud_a = _drifter(_icon(ft.Icons.CLOUD, 150, WHITE, 0.9), DRIFT_SECONDS * 2)
    cloud_b = _drifter(_icon(ft.Icons.CLOUD, 105, WHITE, 0.7), DRIFT_SECONDS * 2)
    cloud_c = _drifter(_icon(ft.Icons.CLOUD, 70, WHITE, 0.55), DRIFT_SECONDS * 2)
    cloud_d = _drifter(_icon(ft.Icons.CLOUD, 90, WHITE, 0.6), DRIFT_SECONDS * 2)
    cloud_e = _drifter(_icon(ft.Icons.CLOUD, 56, WHITE, 0.45), DRIFT_SECONDS * 2)

    # raindrops: (x, y, seconds). Different speeds so the rain feels uneven
    drop_spots = [
        (-0.88, -0.58, 2.2), (-0.80, -0.52, 2.8), (-0.72, -0.57, 2.5),
        (0.80, -0.32, 2.4), (0.88, -0.26, 3.0), (0.72, -0.28, 2.6),
        (-0.52, -0.80, 2.7), (-0.44, -0.74, 2.3),
        (0.62, -0.84, 2.9), (0.70, -0.78, 2.5),
    ]
    drops = [
        _drifter(_icon(ft.Icons.WATER_DROP, 16, "#6F86E8", 0.7), secs)
        for _, _, secs in drop_spots
    ]

    # three layers of water, each with its own wave size and starting point
    wave_back = _wave(170, "#9DB0F5", 0.65, amplitude=16, length=380, phase=0)
    wave_mid = _wave(135, "#6F86E8", 0.78, amplitude=14, length=300, phase=-110)
    wave_front = _wave(100, "#2F4494", 0.92, amplitude=12, length=240, phase=-60)

    # waves sit at the bottom edge, full width (slightly below it so bobbing
    # never shows a gap)
    for wave, height in ((wave_back, 170), (wave_mid, 135), (wave_front, 100)):
        wave.left = 0
        wave.right = 0
        wave.bottom = -20
        wave.height = height

    # ----- button -----
    start_button = ft.FilledButton(
        "Start Now",
        on_click=handle_start,
        style=ft.ButtonStyle(
            bgcolor=SPLASH_BTN,
            color=WHITE,
            shape=ft.RoundedRectangleBorder(radius=36),
            padding=ft.Padding.symmetric(
                horizontal=36 if narrow else 80, vertical=18 if narrow else 22
            ),
            text_style=ft.TextStyle(font_family=LOGO_FONT, size=button_text),
            elevation=10,
            shadow_color=ft.Colors.with_opacity(0.55, SPLASH_BTN),
        ),
    )
    button_pulse = ft.Container(
        content=start_button,
        scale=1.0,
        animate_scale=ft.Animation(int(DRIFT_SECONDS * 1000), ft.AnimationCurve.EASE_IN_OUT),
    )

    moves = [
        (cloud_a, ft.Offset(0, 0), ft.Offset(0.14, 0)),
        (cloud_b, ft.Offset(0, 0), ft.Offset(-0.18, 0)),
        (cloud_c, ft.Offset(0, 0), ft.Offset(0.2, 0)),
        (cloud_d, ft.Offset(0, 0), ft.Offset(-0.15, 0)),
        (cloud_e, ft.Offset(0, 0), ft.Offset(0.22, 0)),
        *[(drop, ft.Offset(0, 0), ft.Offset(0, 8)) for drop in drops],
        (wave_back, ft.Offset(0, 0), ft.Offset(0, 0.06)),
        (wave_mid, ft.Offset(0, 0.04), ft.Offset(0, 0)),
        (wave_front, ft.Offset(0, 0), ft.Offset(0, 0.1)),
    ]

    # ----- logo in the middle of the screen, button down by the waves -----
    logo = ft.Container(
        content=build_welcome_logo(logo_size, SPLASH_NAVY),
        padding=ft.Padding.symmetric(horizontal=20),
    )
    space_above, space_below = (3, 1) if narrow else (1, 1)

    content = ft.Column(
        [
            ft.Container(expand=space_above),
            logo,
            ft.Container(expand=space_below),
            ft.Container(
                content=button_pulse,
                padding=ft.Padding(left=0, top=0, right=0, bottom=BUTTON_LIFT),
            ),
        ],
        expand=True,
        spacing=0,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
    )

    screen = ft.Container(
        expand=True,
        gradient=ft.LinearGradient(
            begin=ft.Alignment(0, -1),
            end=ft.Alignment(0, 1),
            colors=["#8FA3F3", "#B9C9FA", "#EEF2FD"],
            stops=[0.0, 0.5, 1.0],
        ),
        content=ft.Stack(
            [
                # sky: clouds (kept to the top and the sides, away from the logo)
                _placed(cloud_a, -0.82, -0.8),
                _placed(cloud_b, 0.85, -0.55),
                _placed(cloud_c, 0.15, -0.97),
                _placed(cloud_d, -0.5, -0.92),
                _placed(cloud_e, 0.65, -0.92),
                # rain
                *[_placed(drop, x, y) for drop, (x, y, _) in zip(drops, drop_spots)],
                # water: three wavy layers
                wave_back,
                wave_mid,
                wave_front,
                content,
            ],
            expand=True,
        ),
    )

    if page is not None:
        page.run_task(_animate, moves, button_pulse, alive)

    return screen