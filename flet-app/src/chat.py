import asyncio
from datetime import datetime

import flet as ft

from db import chat
from db.admin import current_is_admin

POLL_SECONDS = 2

def _time_label(created_at: str) -> str:
    try:
        return datetime.fromisoformat(created_at).astimezone().strftime("%b %d, %I:%M %p")
    except ValueError:
        return ""



def chat_view(page: ft.Page) -> ft.View:
    me = chat.current_user_id()
    admin = current_is_admin()
    shown_ids: list[int] = []

    messages = ft.ListView(expand=True, spacing=8, auto_scroll=True, padding=10)
    error = ft.Text(color=ft.Colors.RED_400, size=12)
    message_input = ft.TextField(
        hint_text="Message the chat...",
        expand=True,
        max_length=chat.MAX_LENGTH,
        shift_enter=True,
        min_lines=1,
        max_lines=4,
    )

    def bubble(msg: dict) -> ft.Control:
        mine = msg["user_id"] == me
        header = [
            ft.Text(msg["username"], weight=ft.FontWeight.W_600, size=13,
                    color=ft.Colors.AMBER_400 if mine else ft.Colors.BLUE_200),
            ft.Text(_time_label(msg["created_at"]), size=11, color=ft.Colors.GREY_500),
        ]
        if mine or admin:
            header.append(ft.IconButton(
                icon=ft.Icons.DELETE_OUTLINE, icon_size=16, icon_color=ft.Colors.GREY_500,
                tooltip="Delete message",
                on_click=lambda e, mid=msg["id"]: page.run_task(remove, mid),
            ))
        return ft.Row(
            alignment=ft.MainAxisAlignment.END if mine else ft.MainAxisAlignment.START,
            controls=[ft.Container(
                bgcolor=ft.Colors.BLUE_GREY_800 if mine else ft.Colors.GREY_900,
                border_radius=12,
                padding=ft.Padding.symmetric(horizontal=12, vertical=8),
                width=420,
                content=ft.Column(spacing=2, controls=[
                    ft.Row(spacing=8, controls=header),
                    ft.Text(msg["body"], selectable=True),
                ]),
            )],
        )

    def render(rows: list[dict]):
        ids = [r["id"] for r in rows]
        if ids == shown_ids:
            return
        shown_ids[:] = ids
        messages.controls = [bubble(r) for r in rows] or [
            ft.Text("No messages yet. Say hi!", color=ft.Colors.GREY_500)
        ]
        page.update()

    async def refresh():
        rows = await asyncio.to_thread(chat.recent_messages)
        render(rows)

    async def send(e):
        body = message_input.value or ""
        if not body.strip():
            return
        try:
            await asyncio.to_thread(chat.send_message, body)
        except Exception as err:
            error.value = getattr(err, "message", None) or str(err)
            page.update()
            return
        message_input.value = ""
        error.value = ""
        await refresh()
        await message_input.focus()

    async def remove(message_id: int):
        try:
            await asyncio.to_thread(chat.delete_message, message_id)
        except Exception as err:
            error.value = getattr(err, "message", None) or str(err)
            page.update()
            return
        await refresh()

    message_input.on_submit = send

    view = ft.View(
        route="/chat",
        appbar=ft.AppBar(title=ft.Text("General Chat"),
                         bgcolor=ft.Colors.SURFACE_CONTAINER_HIGHEST),
        controls=[
            messages,
            error,
            ft.Row(controls=[
                message_input,
                ft.IconButton(icon=ft.Icons.SEND, tooltip="Send", on_click=send),
            ]),
        ],
    )

    async def poll():
        # Runs until the view leaves the page (route change clears page.views)
        while True:
            try:
                await refresh()
            except Exception:
                pass  # network blip; try again next tick
            await asyncio.sleep(POLL_SECONDS)
            if view not in page.views:
                return

    page.run_task(poll)
    return view