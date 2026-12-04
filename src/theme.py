"""Shared look and feel for Rinconada FloodWatch."""

import flet as ft

BLUE_TOP = "#B4C3F5"
NAV_BG = "#D7DFF8"
CARD = "#F1F0EF"
BTN_SECONDARY = "#E6E6E6"
BTN_PRIMARY = "#000000"
LOGO_BLUE = "#2F4494"
LOGO_RED = "#DD1B1B"
CHIP_COMMUNITY = "#9FB1F3"
CHIP_VERIFIED = "#B4D3AE"
CHIP_LEVEL = "#F4CDCD"
INPUT_AUTH = "#C4B7B7"      # login/register fields
TILE_BG = "#D9D9D9"         # stat tiles
STAT_RED = "#E01B1B"
STAT_GREEN = "#1B6B1B"
STAT_BLUE = "#9DB0F5"
CHIP_LEVEL_TEXT = "#B0504E"

SPACING = 16
RADIUS_CARD = 24
RADIUS_PILL = 30
MAX_CONTENT_WIDTH = 560  # centers content on wide screens


def build_theme() -> ft.Theme:
    return ft.Theme(color_scheme_seed=LOGO_BLUE)


def page_gradient() -> ft.LinearGradient:
    return ft.LinearGradient(
        begin=ft.Alignment(0, -1),
        end=ft.Alignment(0, 0.2),
        colors=[BLUE_TOP, "#FFFFFF"],
    )