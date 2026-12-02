import flet as ft
from nav import bottom_nav
from db.admin import current_is_admin
from db.games import followed_teams, games_this_week
from datetime import datetime
from db.standings import group_standings


def home_view(page: ft.Page) -> ft.View:
    favorites = followed_teams()  # loads the 5 favorited teams
    selected_id = favorites[0]["id"] if favorites else None  # auto selects first option


    def team_logo(url, size=24):
        return ft.Image(src=url, width=size, height=size) if url else ft.Icon(ft.Icons.SPORTS_FOOTBALL, size=size)  # team logo


    def fav_chip(team):
        is_selected = team["id"] == selected_id    # toggle to only show the data for the currently selected team
        return ft.Container(
            expand=True,  # resizes to fit full screen
            padding=8,
            border_radius=12,
            bgcolor=ft.Colors.AMBER_700 if is_selected else ft.Colors.GREY_900,
            on_click=lambda e, t=team: select_team(t),  # t=team so each chip selects its own team
            content=ft.Column(
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=6,
                controls=[
                    ft.Image(src=team["logo_url"], height=36, fit=ft.BoxFit.CONTAIN) if team["logo_url"]    # team logo if exists, otherwise default football icon
                    else ft.Icon(ft.Icons.SPORTS_FOOTBALL, size=40),
                    ft.Text(team["abbreviation"] or team["display_name"], size=12, weight=ft.FontWeight.BOLD, max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),  # team name text
                ],
            ),
        )

    def standing_rows(row):
        is_selected = row["team_id"] == selected_id   # same toggle var
        record = f"{row['wins']}-{row['losses']}" + (f"-{row['ties']}" if row["ties"] else "")  # teams win record

        return ft.Container(
            padding=ft.Padding.symmetric(horizontal=12, vertical=6),
            border_radius=8,
            bgcolor=ft.Colors.AMBER_700 if is_selected else None,
            content=ft.Row(
                spacing=10,
                controls=[
                    ft.Text(str(row["group_rank"]), width=24, weight=ft.FontWeight.BOLD),   # team rank
                    team_logo(row["teams"]["logo_url"]),   # team logo
                    ft.Text(row["teams"]["display_name"], expand=True, max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),  # team name
                    ft.Text(record),  # team record
                ],
            ),
        )

    def game_card(game):
        kickoff = datetime.fromisoformat(game["start_time"]).astimezone()  # converts to local time
        return ft.Card(
            content=ft.Container(
                padding=12,
                content=ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Row(spacing=8, controls=[
                            team_logo(game["away_logo_url"]),
                            ft.Text(game["away_abbreviation"], weight=ft.FontWeight.BOLD),
                            ft.Text("@", color=ft.Colors.GREY_500),
                            team_logo(game["home_logo_url"]),
                            ft.Text(game["home_abbreviation"], weight=ft.FontWeight.BOLD),
                        ]),
                        ft.Text(kickoff.strftime("%a %b %d, %I:%M %p"), size=12, color=ft.Colors.GREY_400),
                    ],
                ),
            )
        )

    def render_favorites():
        fav_row.controls = [fav_chip(t) for t in favorites]



    def render_standings():
        if selected_id is None:
            standings_title.value = "Standings"
            standings_col.controls = [ft.Text("Favorite a team to see standings", color=ft.Colors.GREY_500)]
            return
        name, rows = group_standings(selected_id)  # standings for the selected team's group
        standings_title.value = name or "Standings"
        standings_col.controls = [standing_rows(r) for r in rows] or [ft.Text("No standings yet", color=ft.Colors.GREY_500)]


    def select_team(team):
        nonlocal selected_id  # lets this function change selected_id
        selected_id = team["id"]
        render_favorites()
        render_standings()
        page.update()  # refreshes the screen

    async def go_to_chat(e):
        await page.push_route("/chat")

    async def go_to_teams(e):
        await page.push_route("/teams")

    fav_row = ft.Row(spacing=10)
    render_favorites()
    week_games = games_this_week()

    def close_alert(e):
        game_alert.visible = False
        page.update()
    # Alert for upcoming games this week. Small closable banner at the top of the home page
    game_alert = ft.Container(
        visible=bool(week_games),
        padding=ft.Padding.symmetric(horizontal=14, vertical=10),
        border_radius=10,
        bgcolor=ft.Colors.AMBER_900,
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                ft.Row(
                    spacing=8,
                    expand=True,
                    controls=[
                        ft.Icon(ft.Icons.NOTIFICATIONS_ACTIVE, color=ft.Colors.AMBER_300, size=20),
                        ft.Text(
                            f"{len(week_games)} game{'s' if len(week_games) != 1 else ''} scheduled for your teams this week!",
                            weight=ft.FontWeight.BOLD,
                            size=13,
                            expand=True,
                        ),
                    ],
                ),
                ft.IconButton(ft.Icons.CLOSE, icon_size=18, on_click=close_alert),
            ],
        ),
    )
    games_col = ft.Column(spacing=6, controls=[game_card(g) for g in week_games])
    standings_title = ft.Text(size=20, weight=ft.FontWeight.BOLD)
    standings_col = ft.Column(spacing=2)
    render_standings()


    return ft.View(
        route="/home",
        padding=16,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        scroll=ft.ScrollMode.AUTO,
        navigation_bar=bottom_nav(page, "/home"),
        appbar=ft.AppBar(actions=[
            ft.IconButton(ft.Icons.CHAT, tooltip="General Chat", on_click=go_to_chat),
            ft.IconButton(ft.Icons.GROUP, tooltip="Users", on_click=go_to_teams, visible=current_is_admin()),  # admin only
        ]),
        controls=[
            # Display the upcoming games alert if there are any games this week
            game_alert,
            ft.Text("My Teams", size=20, weight=ft.FontWeight.BOLD),
            fav_row if favorites else ft.Text("No Teams Favorited Yet, Go to Search Tab To Favorite a Team", color=ft.Colors.GREY_500),
            ft.Text("Upcoming Games This Week", size=20, weight=ft.FontWeight.BOLD),
            games_col if week_games else ft.Text("No games this week", color=ft.Colors.GREY_500),
            standings_title,
            standings_col

        ],
    )
