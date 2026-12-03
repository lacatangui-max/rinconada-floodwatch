"""Advisories screen: residents read advisories, staff post and manage them."""

import flet as ft

from constants import ALL_MUNICIPALITIES, MUNICIPALITIES


def build_advisories_view(page: ft.Page, advisory_vm, user, on_back) -> ft.Control:
    """Build the advisories screen. `on_back` is called when Back is pressed."""

    can_post = advisory_vm.can_post
    editing = {"id": None}

    # ----- Form fields (shown to staff and admins only) -----

    form_title = ft.Text("Post an advisory", size=18, weight=ft.FontWeight.BOLD)

    title_field = ft.TextField(label="Title", expand=True)

    message_field = ft.TextField(
        label="Message",
        multiline=True,
        min_lines=3,
        max_lines=6,
        expand=True,
    )

    municipality_field = ft.Dropdown(
        label="Municipality",
        options=[
            ft.DropdownOption(key=name, text=name)
            for name in MUNICIPALITIES + [ALL_MUNICIPALITIES]
        ],
        expand=True,
    )

    form_message = ft.Text("")
    list_column = ft.Column(spacing=10)

    # ----- Helpers -----

    def show_errors(errors):
        title_field.error_text = errors.get("title")
        message_field.error_text = errors.get("message")
        municipality_field.error_text = errors.get("municipality")
        form_message.value = errors.get("_form", "")
        form_message.color = ft.Colors.ERROR

    def clear_form():
        editing["id"] = None
        title_field.value = ""
        message_field.value = ""
        municipality_field.value = None
        form_title.value = "Post an advisory"
        cancel_button.visible = False

    def refresh():
        if can_post:
            rows = advisory_vm.all_advisories()
        else:
            rows = advisory_vm.advisories_for(user["municipality"])

        if rows:
            list_column.controls = [advisory_card(row) for row in rows]
        else:
            list_column.controls = [ft.Text("No advisories right now.")]

    # ----- Actions -----

    def handle_submit(e):
        if editing["id"] is None:
            errors = advisory_vm.post(
                title_field.value,
                message_field.value,
                municipality_field.value,
            )
        else:
            errors = advisory_vm.edit(
                editing["id"],
                title_field.value,
                message_field.value,
                municipality_field.value,
            )

        show_errors(errors)
        if not errors:
            clear_form()
            form_message.value = "Advisory saved."
            form_message.color = ft.Colors.GREEN
            refresh()
        page.update()

    def handle_cancel(e):
        clear_form()
        show_errors({})
        page.update()

    def start_edit(row):
        editing["id"] = row["id"]
        title_field.value = row["title"]
        message_field.value = row["message"]
        municipality_field.value = row["municipality"]
        form_title.value = "Edit advisory"
        cancel_button.visible = True
        show_errors({})
        page.update()

    def toggle_active(row):
        result = advisory_vm.set_active(row["id"], not row["is_active"])
        if result is not None:
            page.show_dialog(ft.SnackBar(content=ft.Text(result)))
        refresh()
        page.update()

    # ----- Cards -----

    def advisory_card(row):
        is_active = bool(row["is_active"])

        header = [
            ft.Text(
                row["title"],
                size=16,
                weight=ft.FontWeight.BOLD,
                expand=True,
            )
        ]
        if can_post:
            header.append(
                ft.Text(
                    "Active" if is_active else "Hidden",
                    color=ft.Colors.GREEN if is_active else ft.Colors.GREY,
                )
            )

        body = [
            ft.Row(header),
            ft.Text(row["message"]),
            ft.Text(
                f"{row['municipality']} - {row['created_at']}",
                size=12,
                color=ft.Colors.GREY,
            ),
        ]

        if can_post:
            body.append(
                ft.Row(
                    [
                        ft.TextButton(
                            "Edit",
                            icon=ft.Icons.EDIT,
                            on_click=lambda e, r=row: start_edit(r),
                        ),
                        ft.TextButton(
                            "Hide" if is_active else "Show",
                            icon=(
                                ft.Icons.VISIBILITY_OFF
                                if is_active
                                else ft.Icons.VISIBILITY
                            ),
                            on_click=lambda e, r=row: toggle_active(r),
                        ),
                    ]
                )
            )

        return ft.Card(
            content=ft.Container(
                padding=16,
                content=ft.Column(body, spacing=8),
            )
        )

    # ----- Buttons -----

    submit_button = ft.FilledButton(
        "Save advisory",
        icon=ft.Icons.SEND,
        on_click=handle_submit,
    )
    cancel_button = ft.OutlinedButton(
        "Cancel edit",
        on_click=handle_cancel,
        visible=False,
    )

    # ----- Layout -----

    controls = [
        ft.TextButton(
            "Back to Home",
            icon=ft.Icons.ARROW_BACK,
            on_click=on_back,
        ),
        ft.Text("Flood Advisories", size=26, weight=ft.FontWeight.BOLD),
        ft.Text("Official notices from authorized staff."),
    ]

    if can_post:
        controls.append(
            ft.Card(
                content=ft.Container(
                    padding=16,
                    content=ft.Column(
                        [
                            form_title,
                            title_field,
                            message_field,
                            municipality_field,
                            ft.Row([submit_button, cancel_button]),
                            form_message,
                        ],
                        spacing=10,
                    ),
                )
            )
        )

    controls += [
        ft.Divider(),
        ft.Text("Advisories", size=20, weight=ft.FontWeight.BOLD),
        list_column,
    ]

    refresh()

    return ft.Column(
        controls,
        spacing=12,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )