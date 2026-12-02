import flet as ft
from db.favorites import remove_favorite
from db.games import followed_teams as load_followed_teams
from nav import bottom_nav

def settings_view(page: ft.Page) -> ft.View:
    # The signed-in user's followed teams, from user_favorites
    followed_teams = load_followed_teams()

    teams_list_column = ft.Column(spacing=10, scroll=ft.ScrollMode.ADAPTIVE)

    def remove_team(team_id: int):
        nonlocal followed_teams
        try:
            remove_favorite(team_id)
        except Exception as err:
            page.show_dialog(ft.SnackBar(ft.Text(getattr(err, "message", str(err)))))
            return
        followed_teams = [t for t in followed_teams if t["id"] != team_id]
        render_teams()
    #Defines how the teams get displayed on screen
    def build_team_row(team: dict) -> ft.Container:
        return ft.Container(
            bgcolor=ft.Colors.GREY_900,
            border_radius=8,
            padding=ft.Padding.symmetric(horizontal=16, vertical=12),
            content=ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Row(
                        spacing=12,
                        controls=[
                            # Display the team's logo if available, otherwise show a default icon  
                            ft.Image(src=team["logo_url"], width=32, height=32) if team["logo_url"]
                            else ft.Icon(ft.Icons.SPORTS_FOOTBALL, color=ft.Colors.AMBER_400),
                            ft.Column(
                                spacing=2,
                                controls=[
                                    ft.Text(team["display_name"], size=16, weight=ft.FontWeight.W_600),
                                    ft.Text("NFL" if team["league"] == "nfl" else "College",
                                            size=12, color=ft.Colors.GREY_400),
                                ],
                            ),
                        ],
                    ),
                    # Button to remove the team from the followed list
                    ft.IconButton(
                        icon=ft.Icons.DELETE_OUTLINE,
                        icon_color=ft.Colors.RED_400,
                        tooltip="Unfollow team",
                        on_click=lambda e, tid=team["id"]: remove_team(tid),
                    ),
                ],
            ),
        )

    def render_teams():
        teams_list_column.controls.clear()
        if not followed_teams:
            teams_list_column.controls.append(
                ft.Container(
                    alignment=ft.Alignment.CENTER,
                    padding=30,
                    content=ft.Text("No followed teams yet.", color=ft.Colors.GREY_500, size=15),
                )
            )
        else:
            for team in followed_teams:
                teams_list_column.controls.append(build_team_row(team))
        page.update()

    # Layout assembly
    render_teams()
    return ft.View(
        route="/settings",
        navigation_bar=bottom_nav(page, "/settings"),
        controls=[
            ft.Container(
                width=600,
                padding=20,
                content=ft.Column(
                    spacing=20,
                    controls=[
                        ft.Text("Manage Followed Teams", size=22, weight=ft.FontWeight.BOLD),
                        ft.Divider(color=ft.Colors.GREY_800),
                        teams_list_column,
                    ],
                ),
            ),
        ],
    )