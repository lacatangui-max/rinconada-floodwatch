"""Shared look and feel for Rinconada FloodWatch."""

import flet as ft

# Layout
BREAKPOINT = 800  # side rail from 800 px wide, bottom bar below that
MAX_CONTENT_WIDTH = 560  # keeps content in a centered column on wide screens
SPACING = 16
RADIUS_CARD = 24
RADIUS_GLASS = 32  # big frosted cards (greeting-style)
RADIUS_PILL = 30

# Fonts (files live in src/assets/fonts/)
LOGO_FONT = "IrishGrover"  # logo and splash button
HEADING_FONT = "Angkor"  # headings and main buttons
BODY_FONT = "AoboshiOne"  # labels, inputs, small text
SERIF_FONT = "Arapey"  # greeting text and card body text
DISPLAY_FONT = "BalooBhaina"  # card titles, stat numbers, nav labels
FONTS = {
    LOGO_FONT: "fonts/IrishGrover-Regular.ttf",
    HEADING_FONT: "fonts/Angkor-Regular.ttf",
    BODY_FONT: "fonts/AoboshiOne-Regular.ttf",
    SERIF_FONT: "fonts/Arapey-Regular.ttf",
    DISPLAY_FONT: "fonts/BalooBhaina2-VariableFont_wght.ttf",
}

# Colors (approximate, from the Figma designs)
BLUE_TOP = "#B4C3F5"
NAV_BG = "#D7DFF8"
CARD = "#F1F0EF"
BTN_SECONDARY = "#E6E6E6"
BTN_PRIMARY = "#000000"
INPUT_AUTH = "#C4B7B7"  # login and register fields
TILE_BG = "#D9D9D9"  # stat tiles

LOGO_BLUE = "#2F4494"
LOGO_RED = "#DD1B1B"
LINK_BLUE = "#1F1FC8"

STAT_RED = "#E01B1B"
STAT_GREEN = "#1B6B1B"
STAT_BLUE = "#9DB0F5"

CHIP_COMMUNITY = "#9FB1F3"
CHIP_VERIFIED = "#B4D3AE"
CHIP_LEVEL = "#F4CDCD"
CHIP_LEVEL_TEXT = "#B0504E"

# Splash screen (photo background)
SPLASH_IMAGE = "splash_bg.png"  # lives in src/assets/
SPLASH_NAVY = "#0B1B5E"  # splash text
SPLASH_BTN = "#141F78"  # Start Now button


# ---------------------------------------------------------------
# Light / dark palette. Call these functions (not the constants)
# anywhere a color has to change with dark mode.
# main.py calls set_dark(...) before every redraw.
# ---------------------------------------------------------------
_state = {"dark": False}


def set_dark(value: bool) -> None:
    _state["dark"] = bool(value)


def is_dark() -> bool:
    return _state["dark"]


def card_color() -> str:
    return "#262B4D" if is_dark() else CARD


def tile_color() -> str:
    return "#343B6B" if is_dark() else TILE_BG


def text_color() -> str:
    return "#F1F3FF" if is_dark() else ft.Colors.BLACK


def nav_color() -> str:
    return "#151A38" if is_dark() else NAV_BG


def logo_blue() -> str:
    return "#9DB0F5" if is_dark() else LOGO_BLUE


def logo_flood() -> str:
    return ft.Colors.WHITE if is_dark() else ft.Colors.BLACK


def link_color() -> str:
    return "#8FA2FF" if is_dark() else LINK_BLUE


def stat_green() -> str:
    return "#6FD46F" if is_dark() else STAT_GREEN


def accent_text() -> str:
    """Accent color for small text (status labels)."""
    return "#9DB0F5" if is_dark() else SPLASH_BTN


def selected_chip() -> str:
    """Fill of a selected flood-level chip (white text sits on it)."""
    return "#4457D6" if is_dark() else SPLASH_BTN


def primary_btn() -> str:
    return "#4457D6" if is_dark() else BTN_PRIMARY


def heading_color() -> str:
    return "#C9D3FF" if is_dark() else SPLASH_NAVY


# ---------------------------------------------------------------
# Frosted glass, as on the greeting screen: a translucent card with
# a thin light border and a soft, wide shadow.
# Use for big cards and panels. Inputs and chips stay solid
# (card_color) because a see-through fill would show their shadow.
# ---------------------------------------------------------------
def glass_color(opacity: float = 0.72) -> str:
    base = "#262B4D" if is_dark() else "#FFFFFF"
    return ft.Colors.with_opacity(opacity, base)


def glass_border() -> ft.Border:
    edge = 0.15 if is_dark() else 0.9
    return ft.Border.all(1.5, ft.Colors.with_opacity(edge, ft.Colors.WHITE))


def glass_shadow(soft: bool = False) -> ft.BoxShadow:
    """Wide shadow for big cards; soft=True is lighter, for list items."""
    base = ft.Colors.BLACK if is_dark() else SPLASH_NAVY
    strength = 0.35 if is_dark() else 0.18
    return ft.BoxShadow(
        blur_radius=16 if soft else 40,
        color=ft.Colors.with_opacity(strength * (0.7 if soft else 1.0), base),
        offset=ft.Offset(0, 5 if soft else 14),
    )


def build_theme() -> ft.Theme:
    """Return the app-wide Flet theme."""
    return ft.Theme(color_scheme_seed=LOGO_BLUE)


def page_gradient() -> ft.LinearGradient:
    """Pale blue fading to white (dark navy in dark mode)."""
    return ft.LinearGradient(
        begin=ft.Alignment(0, -1),
        end=ft.Alignment(0, 0.2),
        colors=["#1B2145", "#0E1126"] if is_dark() else [BLUE_TOP, "#FFFFFF"],
    )


def splash_gradient() -> ft.LinearGradient:
    """White at the top, fading to periwinkle at the bottom right."""
    return ft.LinearGradient(
        begin=ft.Alignment(-1, -1),
        end=ft.Alignment(1, 1),
        colors=["#FFFFFF", "#FFFFFF", "#9DB0F5"],
        stops=[0.0, 0.35, 1.0],
    )


def splash_background() -> ft.Container:
    """Full-screen photo of the flooded river and town."""
    return ft.Container(
        expand=True,
        image=ft.DecorationImage(
            src=SPLASH_IMAGE,
            fit=ft.BoxFit.COVER,
            alignment=ft.Alignment(0, -0.2),  # was (0, 0.6): shows more sky
        ),
    )


def splash_overlay() -> ft.Container:
    """Light fade at the bottom so the Start Now button stands out."""
    return ft.Container(
        expand=True,
        gradient=ft.LinearGradient(
            begin=ft.Alignment(0, -1),
            end=ft.Alignment(0, 1),
            colors=[
                ft.Colors.with_opacity(0.0, SPLASH_NAVY),
                ft.Colors.with_opacity(0.0, SPLASH_NAVY),
                ft.Colors.with_opacity(0.35, SPLASH_NAVY),
            ],
            stops=[0.0, 0.7, 1.0],
        ),
    )


def app_gradient() -> ft.LinearGradient:
    """Plain sky-blue gradient (dark navy in dark mode)."""
    if is_dark():
        return ft.LinearGradient(
            begin=ft.Alignment(0, -1),
            end=ft.Alignment(0, 1),
            colors=["#1B2145", "#141A38", "#0E1126"],
            stops=[0.0, 0.55, 1.0],
        )
    return ft.LinearGradient(
        begin=ft.Alignment(0, -1),
        end=ft.Alignment(0, 1),
        colors=[BLUE_TOP, "#EEF2FD", "#DCE6FF"],
        stops=[0.0, 0.55, 1.0],
    )


# ---------------------------------------------------------------
# Sky decoration: still clouds and bubbles behind every screen.
# (Only the greeting screen animates them.)
# ---------------------------------------------------------------
def _bubble(size: int, opacity: float = 0.45) -> ft.Container:
    base = "#9DB0F5" if is_dark() else ft.Colors.WHITE
    return ft.Container(
        width=size,
        height=size,
        border_radius=size,
        bgcolor=ft.Colors.with_opacity(opacity * 0.5, base),
        border=ft.Border.all(1.5, ft.Colors.with_opacity(opacity + 0.2, base)),
    )


def _cloud(size: int, opacity: float) -> ft.Icon:
    if is_dark():
        color = ft.Colors.with_opacity(opacity * 0.3, "#9DB0F5")
    else:
        color = ft.Colors.with_opacity(opacity, ft.Colors.WHITE)
    return ft.Icon(ft.Icons.CLOUD, size=size, color=color)


def _placed(control: ft.Control, x: float, y: float) -> ft.Container:
    """Place a control at a fraction of the screen (-1..1)."""
    return ft.Container(content=control, alignment=ft.Alignment(x, y), expand=True)


def sky_decor() -> ft.Stack:
    """Still clouds and bubbles, drawn behind the content of a screen."""
    return ft.Stack(
        [
            _placed(_cloud(120, 0.55), -0.85, -0.75),
            _placed(_cloud(84, 0.4), 0.9, -0.45),
            _placed(_bubble(54), -0.75, 0.15),
            _placed(_bubble(30), -0.9, 0.55),
            _placed(_bubble(74, 0.35), 0.8, 0.2),
            _placed(_bubble(22), 0.65, 0.6),
            _placed(_bubble(40, 0.35), 0.35, -0.85),
        ],
        expand=True,
    )


def themed_background(
    content: ft.Control, soft: bool = True, decor: bool = True
) -> ft.Container:
    """Put any screen on the app gradient, with clouds and bubbles behind it.

    soft is kept so existing calls in main.py don't break. Pass decor=False
    for a screen that draws its own sky (the greeting).
    """
    if not decor:
        return ft.Container(expand=True, gradient=app_gradient(), content=content)
    return ft.Container(
        expand=True,
        gradient=app_gradient(),
        content=ft.Stack(
            [sky_decor(), ft.Container(content=content, expand=True)],
            expand=True,
        ),
    )