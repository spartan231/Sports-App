import os

import flet as ft
from dotenv import load_dotenv, find_dotenv
from supabase import create_client, Client

load_dotenv(find_dotenv())

_SESSION_KEY = "supabase_client"


def _new_client() -> Client:
    return create_client(os.environ["SUPABASE_URL"], os.environ["SUPABASE_ANON_KEY"])


# Used only outside a running Flet app (scripts, tests)
_fallback: Client | None = None


def get_client() -> Client:
    """Return the Supabase client for the current browser session.

    Each Flet session (browser tab/window, or the desktop app) gets its own
    client, so signing in or out in one window doesn't change who is signed
    in anywhere else. Flet tracks the current page for every event handler
    and page.run_task, and asyncio.to_thread carries it along too.
    """
    global _fallback
    try:
        page = ft.context.page
    except RuntimeError:
        if _fallback is None:
            _fallback = _new_client()
        return _fallback

    store = page.session.store
    client = store.get(_SESSION_KEY)
    if client is None:
        client = _new_client()
        store.set(_SESSION_KEY, client)
    return client


def close_client(page: ft.Page):
    """Drop a closed session's client and stop its token refresh timer."""
    client = page.session.store.get(_SESSION_KEY)
    if client is None:
        return
    try:
        # "local" ends only this session, not the user's other windows/devices
        client.auth.sign_out({"scope": "local"})
    except Exception:
        pass
    page.session.store.remove(_SESSION_KEY)


class _SessionClient:
    """Stands in for a Client and forwards to the current session's client,
    so existing `from supabase_client import supabase` code keeps working."""

    def __getattr__(self, name):
        return getattr(get_client(), name)


supabase: Client = _SessionClient()  # type: ignore[assignment]
