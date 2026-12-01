import flet as ft

from home import home_view
from settings import settings_view
from signin import signin_view
from signup import signup_view
from supabase_client import supabase
from search import search_view


PUBLIC_ROUTES = ["/", "/signup"]
TAB_VIEWS = {
    "/home": home_view,
    "/search": search_view,
    "/settings": settings_view,
}

def main(page: ft.Page):
    page.theme_mode = ft.ThemeMode.DARK

    def is_logged_in() -> bool:
        try:
            return supabase.auth.get_user() is not None
        except Exception:
            return False


    def route_change(e=None):
        route = page.route

        if route not in PUBLIC_ROUTES and not is_logged_in():
            route = "/"
        elif route in PUBLIC_ROUTES and is_logged_in():
            route = "/home"
        page.route = route

        page.views.clear()
        if page.route in TAB_VIEWS:
            page.views.append(TAB_VIEWS[page.route](page))
        else:
            page.views.append(signin_view(page))
            if page.route == "/signup":
                page.views.append(signup_view(page))
        page.update()


    async def view_pop(e):
        page.views.pop()
        await page.push_route(page.views[-1].route)

    page.on_route_change = route_change
    page.on_view_pop = view_pop
    route_change()


if __name__ == "__main__":
    ft.run(main)