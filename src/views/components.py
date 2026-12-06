"""Small reusable UI pieces that follow the FloodWatch design."""

import flet as ft

from theme import (
    BODY_FONT,
    DISPLAY_FONT,
    INPUT_AUTH,
    LOGO_FONT,
    LOGO_RED,
    RADIUS_GLASS,
    RADIUS_PILL,
    SPLASH_NAVY,
    card_color,
    glass_border,
    glass_color,
    glass_shadow,
    logo_blue,
    logo_flood,
)
from theme import text_color as theme_text_color


def logo_text(value: str, size: int, color: str) -> ft.Text:
    """Text in the logo font with the soft drop shadow from the design."""
    return ft.Text(
        value,
        font_family=LOGO_FONT,
        size=size,
        color=color,
        style=ft.TextStyle(
            shadow=ft.BoxShadow(
                blur_radius=4,
                color=ft.Colors.with_opacity(0.35, ft.Colors.BLACK),
                offset=ft.Offset(2, 3),
            )
        ),
    )


def build_logo(size: int = 34, text_color: str = ft.Colors.BLACK) -> ft.Control:
    """Return the 'Rinconada / Flood Watch' wordmark.

    text_color is used for 'Flood'. Rinconada follows the logo blue (lighter
    in dark mode) and Watch stays red.
    """
    return ft.Column(
        controls=[
            logo_text("Rinconada", size, logo_blue()),
            ft.Row(
                controls=[
                    logo_text("Flood", int(size * 0.7), text_color),
                    logo_text("Watch", int(size * 0.7), LOGO_RED),
                ],
                spacing=6,
                alignment=ft.MainAxisAlignment.CENTER,
            ),
        ],
        spacing=0,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
    )


def build_header_logo() -> ft.Control:
    """The one-line 'Rinconada Flood Watch' title shared by every main screen."""
    return ft.Row(
        controls=[
            logo_text("Rinconada", 26, logo_blue()),
            logo_text("Flood", 22, logo_flood()),
            logo_text("Watch", 22, LOGO_RED),
        ],
        alignment=ft.MainAxisAlignment.CENTER,
        spacing=8,
        wrap=True,
    )


def build_welcome_logo(size: int = 44, text_color: str = SPLASH_NAVY) -> ft.Control:
    """Return 'Welcome to' above the wordmark, as on the splash screen."""
    return ft.Column(
        controls=[
            logo_text("Welcome to", int(size * 0.6), text_color),
            build_logo(size, text_color),
        ],
        spacing=0,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
    )


def glass_card(
    content: ft.Control,
    radius: int = RADIUS_GLASS,
    padding: int = 20,
    on_click=None,
    soft: bool = False,
) -> ft.Container:
    """A frosted-glass card like the greeting screen's: translucent fill,
    thin light border, soft wide shadow. soft=True uses a lighter shadow."""
    return ft.Container(
        content=content,
        bgcolor=glass_color(),
        border=glass_border(),
        border_radius=radius,
        padding=padding,
        shadow=glass_shadow(soft=soft),
        on_click=on_click,
    )


def auth_label(value: str) -> ft.Text:
    """A field label in the body font."""
    return ft.Text(value, font_family=BODY_FONT, size=15, color=SPLASH_NAVY)


def auth_field(hint: str, password: bool = False) -> ft.TextField:
    """A rounded mauve input field, as in the login and register designs."""
    return ft.TextField(
        hint_text=hint,
        hint_style=ft.TextStyle(font_family=BODY_FONT, color="#5A4E4E"),
        text_style=ft.TextStyle(font_family=BODY_FONT, color="#1F1B1B"),
        password=password,
        can_reveal_password=password,
        filled=True,
        bgcolor=INPUT_AUTH,
        border_radius=RADIUS_PILL,
        border_color=ft.Colors.TRANSPARENT,
        content_padding=16,
    )


def build_auth_page(form: ft.Control) -> ft.Control:
    """Transparent page (the sky background shows through) with the form on a
    frosted-glass card, in a centered, width-limited column.

    On a phone the form fills the width; on a desktop it sits in a narrower
    column in the middle of the window.
    """
    card = glass_card(form, radius=40, padding=24)
    return ft.Container(
        expand=True,
        padding=24,
        content=ft.Column(
            controls=[
                ft.ResponsiveRow(
                    controls=[
                        ft.Container(
                            content=card,
                            col={"xs": 12, "sm": 10, "md": 6, "lg": 4},
                        )
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                )
            ],
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        ),
    )


# ----- Form pieces used by the Reports design (light grey, navy in dark mode) -----


def soft_shadow() -> ft.BoxShadow:
    """The soft drop shadow under fields, chips and cards."""
    return ft.BoxShadow(
        blur_radius=8,
        color=ft.Colors.with_opacity(0.25, ft.Colors.BLACK),
        offset=ft.Offset(0, 4),
    )


def form_label(value: str) -> ft.Text:
    """A bold uppercase label above a field, as in the Reports design."""
    return ft.Text(
        value.upper(),
        font_family=DISPLAY_FONT,
        size=14,
        weight=ft.FontWeight.BOLD,
        color=theme_text_color(),
    )


def shadowed(control: ft.Control, radius: int = RADIUS_PILL) -> ft.Container:
    """Wrap a control in a rounded box with a soft shadow."""
    return ft.Container(
        content=control,
        bgcolor=card_color(),
        border_radius=radius,
        shadow=soft_shadow(),
    )


def pill_field(hint: str = "", radius: int = RADIUS_PILL, **kwargs) -> ft.TextField:
    """A rounded input with no outline. Wrap it with shadowed()."""
    return ft.TextField(
        hint_text=hint,
        hint_style=ft.TextStyle(font_family=BODY_FONT),
        text_style=ft.TextStyle(font_family=BODY_FONT),
        filled=True,
        bgcolor=card_color(),
        border_radius=radius,
        border_color=ft.Colors.TRANSPARENT,
        content_padding=ft.Padding.symmetric(horizontal=18, vertical=14),
        **kwargs,
    )


def pill_dropdown(
    options, value=None, hint=""
) -> tuple[ft.Dropdown, ft.Container]:
    """A rounded dropdown. Returns (dropdown, box to put on screen).

    The dropdown is transparent and fills a colored box, because Flet's
    Dropdown ignores bgcolor and sizes itself to its content.
    """
    dropdown = ft.Dropdown(
        options=options,
        value=value,
        hint_text=hint,
        hint_style=ft.TextStyle(font_family=BODY_FONT),
        text_style=ft.TextStyle(font_family=BODY_FONT),
        filled=False,
        border_color=ft.Colors.TRANSPARENT,
        content_padding=ft.Padding.symmetric(horizontal=18, vertical=0),
        expand=True,
    )
    return dropdown, shadowed(ft.Row([dropdown]))