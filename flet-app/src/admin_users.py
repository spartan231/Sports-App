import asyncio
from datetime import datetime

import flet as ft

from db import admin
from db.favorites import current_user_id

ROLES = ["member", "admin"]


def _joined_label(created_at: str) -> str:
    try:
        return "Joined " + datetime.fromisoformat(created_at).astimezone().strftime("%b %d, %Y")
    except ValueError:
        return ""


def users_view(page: ft.Page) -> ft.View:
    # Admins see every profile through RLS; the admin_* functions reject
    # non-admins, so this view only decides what to show
    me = current_user_id()

    users_list = ft.ListView(expand=True, spacing=10, padding=10)
    error = ft.Text(color=ft.Colors.RED_400, size=12)

    def show_error(err: Exception):
        error.value = getattr(err, "message", None) or str(err)
        page.update()

    def user_row(user: dict) -> ft.Container:
        mine = user["id"] == me
        details = ft.Column(spacing=2, controls=[
            ft.Text(user["username"] + (" (you)" if mine else ""),
                    size=16, weight=ft.FontWeight.W_600),
            ft.Text(_joined_label(user["created_at"]), size=12, color=ft.Colors.GREY_400),
        ])

        # The database refuses to change your own role or delete yourself,
        # so don't offer it
        if mine:
            actions = [ft.Text(user["role"].capitalize(), color=ft.Colors.AMBER_400)]
        else:
            actions = [
                ft.Dropdown(
                    value=user["role"],
                    width=140,
                    dense=True,
                    options=[ft.DropdownOption(key=r, text=r.capitalize()) for r in ROLES],
                    on_select=lambda e, uid=user["id"]: page.run_task(
                        change_role, uid, e.control.value),
                ),
                ft.IconButton(
                    icon=ft.Icons.DELETE_OUTLINE,
                    icon_color=ft.Colors.RED_400,
                    tooltip="Delete user",
                    on_click=lambda e, u=user: confirm_delete(u),
                ),
            ]

        return ft.Container(
            bgcolor=ft.Colors.GREY_900,
            border_radius=8,
            padding=ft.Padding.symmetric(horizontal=16, vertical=12),
            content=ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Row(spacing=12, controls=[
                        ft.Icon(ft.Icons.PERSON, color=ft.Colors.BLUE_200),
                        details,
                    ]),
                    ft.Row(spacing=8, controls=actions),
                ],
            ),
        )

    async def refresh():
        try:
            rows = await asyncio.to_thread(admin.list_users)
        except Exception as err:
            show_error(err)
            return
        users_list.controls = [user_row(u) for u in rows]
        page.update()

    async def change_role(user_id: str, role: str):
        try:
            await asyncio.to_thread(admin.set_role, user_id, role)
            error.value = ""
        except Exception as err:
            show_error(err)
        # Reload either way so the dropdown shows the role actually saved
        await refresh()

    async def delete(user_id: str):
        page.pop_dialog()
        try:
            await asyncio.to_thread(admin.delete_user, user_id)
            error.value = ""
        except Exception as err:
            show_error(err)
            return
        await refresh()

    def confirm_delete(user: dict):
        page.show_dialog(ft.AlertDialog(
            modal=True,
            title=ft.Text("Delete user?"),
            content=ft.Text(
                f"This permanently deletes {user['username']}, "
                "their followed teams and their chat messages."
            ),
            actions=[
                ft.TextButton("Cancel", on_click=lambda e: page.pop_dialog()),
                ft.TextButton(
                    "Delete",
                    style=ft.ButtonStyle(color=ft.Colors.RED_400),
                    on_click=lambda e, uid=user["id"]: page.run_task(delete, uid),
                ),
            ],
        ))

    view = ft.View(
        route="/teams",
        appbar=ft.AppBar(
            title=ft.Text("Users"),
            bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST,
            actions=[ft.IconButton(icon=ft.Icons.REFRESH, tooltip="Refresh",
                                   on_click=lambda e: page.run_task(refresh))],
        ),
        controls=[users_list, error],
    )

    page.run_task(refresh)
    return view
