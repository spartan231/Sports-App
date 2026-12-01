from supabase_client import supabase


def group_standings(team_id):
    mine = (
        supabase.table("standings")
        .select("season, league, group_name")
        .eq("team_id", team_id)
        .order("season", desc=True)
        .limit(1)
        .execute()
        .data
    )
    if not mine:
        return None, []
    g = mine[0]
    rows = (
        supabase.table("standings")
        .select("team_id, group_rank, wins, losses, ties, conf_record, teams(display_name, abbreviation, logo_url)")
        .eq("season", g["season"])
        .eq("league", g["league"])
        .eq("group_name", g["group_name"])
        .order("group_rank")
        .execute()
        .data
    )
    return g["group_name"], rows
