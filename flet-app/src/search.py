import flet as ft
from nav import bottom_nav
from db.teams import list_teams
from db.favorites import add_favorite, remove_favorite
from db.games import followed_teams



def search_view(page: ft.Page) -> ft.View:

    def team_card(team):
        is_fav = team["id"] in fav_ids  # checks if team is already favorited
        star = ft.IconButton(
            icon=ft.Icons.STAR if is_fav else ft.Icons.STAR_BORDER,
            icon_color=ft.Colors.AMBER if is_fav else ft.Colors.GREY_500,
            on_click=lambda e, t=team: toggle_fav(e, t),  # t=team so each star toggles its own team
        )
        return ft.Card(
            content=ft.Container(
                padding=8,
                content=ft.ListTile(
                    leading=ft.Image(src=team["logo_url"], width=32, height=32) if team["logo_url"] else None,
                    title=ft.Text(team["display_name"]),
                    subtitle=ft.Text("NFL" if team["league"] == "nfl" else team["conference"] or "College"),  # shows NFL, otherwise the college conference
                    trailing=star,
                ),
            )
        )

    def toggle_fav(e, team):
        star = e.control
        if team["id"] in fav_ids:
            remove_favorite(team["id"])
            fav_ids.discard(team["id"])
            star.icon = ft.Icons.STAR_BORDER
            star.icon_color = ft.Colors.GREY_500
        else:
            try:
                add_favorite(team["id"])
            except Exception as err:
                page.show_dialog(ft.SnackBar(ft.Text(getattr(err, "message", str(err)))))  # shows error popup if favoriting fails
                return
            fav_ids.add(team["id"])
            star.icon = ft.Icons.STAR
            star.icon_color = ft.Colors.AMBER
        star.update()  # only updates the star instead of the whole page

    def filter_teams(e): 
        text = e.control.value.strip().lower()  # lowercase so the search is not case sensitive
        team_list.controls = [
            team_card(t) for t in teams
            if text in t["display_name"].lower()  # only keeps teams that match the search
        ]
        team_list.update()


    search_bar = ft.TextField(label="Search For Teams", width=400, on_change=filter_teams)
    teams = list_teams()

    fav_ids = {t["id"] for t in followed_teams()}  # ids of the user's favorited teams


    rows = [team_card(team) for team in teams]
    team_list = ft.ListView(controls=rows, expand=True)


    return ft.View(
        route="/search",
        navigation_bar=bottom_nav(page, "/search"),
        appbar=ft.AppBar(title=ft.Text("Teams")),
        controls=[
            search_bar,
            team_list
        ],
    )