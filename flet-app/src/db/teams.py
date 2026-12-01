from supabase_client import supabase


def list_teams(league=None):
    query = (
        supabase.table("teams")
        .select("id, league, display_name, abbreviation, conference, logo_url")
        .eq("followable", True)
    )
    if league:
        query = query.eq("league", league)
    return query.order("league").order("display_name").execute().data
