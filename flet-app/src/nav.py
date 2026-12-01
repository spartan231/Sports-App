import flet as ft
from supabase_client import supabase


TABS = [
    ("/logout", ft.Icons.LOGOUT_OUTLINED, ft.Icons.LOGOUT, "Log Out"),
    ("/home", ft.Icons.HOME_OUTLINED, ft.Icons.HOME, "Home"),
    ("/search", ft.Icons.SEARCH_OUTLINED, ft.Icons.SEARCH, "Search"),
    ("/settings", ft.Icons.SETTINGS_OUTLINED, ft.Icons.SETTINGS, "Settings"),
]


def bottom_nav(page: ft.Page, current_route: str) -> ft.NavigationBar:
    async def on_change(e):
        route = TABS[e.control.selected_index][0]
        if route == "/logout":
            # "local" signs out this window only, not the user's other devices
            supabase.auth.sign_out({"scope": "local"})
            route = "/"
        await page.push_route(route)

    return ft.NavigationBar(
        selected_index=[t[0] for t in TABS].index(current_route),
        on_change=on_change,
        destinations=[
            ft.NavigationBarDestination(icon=i, selected_icon=s, label=l)
            for _, i, s, l in TABS
        ],
    )