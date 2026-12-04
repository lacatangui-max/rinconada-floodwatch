"""Shared look and feel for Rinconada FloodWatch."""

import flet as ft

# Layout
BREAKPOINT = 900  # window width where the bottom bar becomes a side rail
MAX_CONTENT_WIDTH = 560  # keeps content in a centered column on wide screens
SPACING = 16
RADIUS_CARD = 24
RADIUS_PILL = 30

# Fonts (files live in src/assets/fonts/)
LOGO_FONT = "IrishGrover"  # logo and splash button
HEADING_FONT = "Angkor"  # headings and main buttons
BODY_FONT = "AoboshiOne"  # labels, inputs, small text
FONTS = {
    LOGO_FONT: "fonts/IrishGrover-Regular.ttf",
    HEADING_FONT: "fonts/Angkor-Regular.ttf",
    BODY_FONT: "fonts/AoboshiOne-Regular.ttf",
}

SERIF_FONT = "Arapey"  # greeting text and card body text
FONTS = {
    LOGO_FONT: "fonts/IrishGrover-Regular.ttf",
    HEADING_FONT: "fonts/Angkor-Regular.ttf",
    BODY_FONT: "fonts/AoboshiOne-Regular.ttf",
    SERIF_FONT: "fonts/Arapey-Regular.ttf",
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

STAT_RED = "#E01B1B"
STAT_GREEN = "#1B6B1B"
STAT_BLUE = "#9DB0F5"

CHIP_COMMUNITY = "#9FB1F3"
CHIP_VERIFIED = "#B4D3AE"
CHIP_LEVEL = "#F4CDCD"
CHIP_LEVEL_TEXT = "#B0504E"

LINK_BLUE = "#1F1FC8"


def build_theme() -> ft.Theme:
    """Return the app-wide Flet theme."""
    return ft.Theme(color_scheme_seed=LOGO_BLUE)


def page_gradient() -> ft.LinearGradient:
    """Pale blue fading to white, as in the designs."""
    return ft.LinearGradient(
        begin=ft.Alignment(0, -1),
        end=ft.Alignment(0, 0.2),
        colors=[BLUE_TOP, "#FFFFFF"],
    )

def splash_gradient() -> ft.LinearGradient:
    """White at the top, fading to periwinkle at the bottom right."""
    return ft.LinearGradient(
        begin=ft.Alignment(-1, -1),
        end=ft.Alignment(1, 1),
        colors=["#FFFFFF", "#FFFFFF", "#9DB0F5"],
        stops=[0.0, 0.35, 1.0],
    )