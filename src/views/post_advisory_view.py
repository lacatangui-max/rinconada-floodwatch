"""Post advisory (staff and admin): form with a live "Preview on Home" card."""

from datetime import datetime

import flet as ft

from constants import ALL_MUNICIPALITIES, MUNICIPALITIES
from theme import (
    CHIP_LEVEL,
    CHIP_LEVEL_TEXT,
    DISPLAY_FONT,
    HEADING_FONT,
    RADIUS_CARD,
    RADIUS_PILL,
    SERIF_FONT,
    glass_border,
    glass_color,
    glass_shadow,
    heading_color,
    primary_btn,
    text_color,
    tile_color,
)
from views.components import (
    build_header_logo,
    form_label,
    pill_dropdown,
    pill_field,
    shadowed,
)


def _wide(field: ft.TextField, radius: int = RADIUS_PILL) -> ft.Container:
    """Stretch a field to the full width of its container."""
    field.expand = True
    return shadowed(ft.Row([field]), radius)


def _section(label: str, control: ft.Control) -> ft.Control:
    return ft.Column([form_label(label), control], spacing=6)


def build_post_advisory_view(
    page: ft.Page, advisory_vm, on_back, on_view_all
) -> ft.Control:
    """on_back returns to Home; on_view_all opens the full advisories list."""
    issued = datetime.now().strftime("%b %d, %Y %I:%M %p")

    # ---------- form fields ----------
    title_field = pill_field("Advisory title")
    message_field = pill_field(
        "What should residents know?",
        radius=20,
        multiline=True,
        min_lines=3,
        max_lines=6,
    )
    municipality_field, municipality_box = pill_dropdown(
        [
            ft.DropdownOption(key=name, text=name)
            for name in MUNICIPALITIES + [ALL_MUNICIPALITIES]
        ],
        hint="Choose a municipality",
    )
    form_message = ft.Text("", color=ft.Colors.ERROR)

    # ---------- preview card ----------
    chip_text = ft.Text("", size=12, font_family=SERIF_FONT, color=CHIP_LEVEL_TEXT)
    preview_title = ft.Text(
        "",
        size=16,
        weight=ft.FontWeight.BOLD,
        font_family=DISPLAY_FONT,
        color=text_color(),
    )
    preview_message = ft.Text(
        "", size=14, font_family=SERIF_FONT, color=text_color()
    )
    preview_issued = ft.Text(
        f"Issued {issued}", size=12, font_family=SERIF_FONT, color=text_color()
    )

    def set_preview():
        place = municipality_field.value or "Municipality"
        chip_text.value = f"Official advisory - {place}"
        preview_title.value = (title_field.value or "").strip() or "Title"
        preview_message.value = (message_field.value or "").strip()
        preview_message.visible = bool(preview_message.value)

    def on_edit(e):
        set_preview()
        page.update()

    title_field.on_change = on_edit
    message_field.on_change = on_edit
    # Support both Flet dropdown selection event styles.
    municipality_field.on_change = on_edit
    municipality_field.on_select = on_edit

    set_preview()

    preview_card = ft.Container(
        content=ft.Column(
            [
                ft.Text(
                    "PREVIEW ON HOME",
                    size=14,
                    weight=ft.FontWeight.W_900,
                    font_family=DISPLAY_FONT,
                    color=text_color(),
                ),
                ft.Container(
                    content=chip_text,
                    bgcolor=CHIP_LEVEL,
                    border_radius=RADIUS_PILL,
                    padding=ft.Padding(left=12, top=3, right=12, bottom=3),
                ),
                preview_title,
                preview_message,
                preview_issued,
            ],
            spacing=6,
        ),
        bgcolor=glass_color(),
        border=glass_border(),
        border_radius=RADIUS_CARD,
        padding=18,
        shadow=glass_shadow(soft=True),
    )

    # ---------- actions ----------
    def publish(e):
        errors = advisory_vm.post(
            title_field.value,
            message_field.value,
            municipality_field.value,
        )
        title_field.error_text = errors.get("title")
        message_field.error_text = errors.get("message")
        municipality_field.error_text = errors.get("municipality")
        form_message.value = errors.get("_form", "")
        if errors:
            page.update()
            return

        on_back(e)
        page.show_dialog(ft.SnackBar(content=ft.Text("Advisory published.")))

    def button_style(bg, fg):
        return ft.ButtonStyle(
            bgcolor=bg,
            color=fg,
            shape=ft.RoundedRectangleBorder(radius=RADIUS_PILL),
            text_style=ft.TextStyle(font_family=HEADING_FONT, size=16),
        )

    cancel_button = ft.FilledButton(
        "Cancel",
        on_click=on_back,
        expand=1,
        height=48,
        style=button_style(tile_color(), text_color()),
    )
    publish_button = ft.FilledButton(
        "Publish",
        on_click=publish,
        expand=1,
        height=48,
        style=button_style(primary_btn(), ft.Colors.WHITE),
    )

    return ft.Container(
        content=ft.Column(
            [
                ft.Row([build_header_logo()], alignment=ft.MainAxisAlignment.CENTER),
                ft.Text(
                    "Post advisory",
                    size=26,
                    weight=ft.FontWeight.BOLD,
                    font_family=DISPLAY_FONT,
                    color=heading_color(),
                ),
                _section("Title", _wide(title_field)),
                _section("Message", _wide(message_field, 20)),
                _section("Municipality", municipality_box),
                preview_card,
                form_message,
                ft.Row([cancel_button, publish_button], spacing=16),
                ft.TextButton("View all advisories", on_click=on_view_all),
            ],
            spacing=14,
            scroll=ft.ScrollMode.AUTO,
            horizontal_alignment=ft.CrossAxisAlignment.STRETCH,
        ),
        padding=20,
        expand=True,
    )