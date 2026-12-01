import flet as ft

from admin_users import users_view
from chat import chat_view
from db.admin import current_is_admin, forget_role
from home import home_view
from search import search_view
from settings import settings_view
from signin import signin_view
from signup import signup_view
from supabase_client import close_client, supabase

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

        logged_in = is_logged_in()
        if not logged_in:
            # Covers sign-out, expired sessions and deleted users
            forget_role()
        if route not in PUBLIC_ROUTES and not logged_in:
            route = "/"
        elif route in PUBLIC_ROUTES and logged_in:
            route = "/home"
        elif route == "/teams" and not current_is_admin():
            # Members will get their favorite teams view at /teams; until
            # it's built, send them home
            route = "/home"
        page.route = route

        page.views.clear()
        if page.route in TAB_VIEWS:
            page.views.append(TAB_VIEWS[page.route](page))
        elif page.route in ("/chat", "/teams"):
            page.views.append(home_view(page))  # underneath, so back arrow returns home
            page.views.append(chat_view(page) if page.route == "/chat" else users_view(page))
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
    page.on_close = lambda e: close_client(page)
    route_change()


if __name__ == "__main__":
    ft.run(main)