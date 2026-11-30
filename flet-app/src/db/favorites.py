from supabase_client import supabase


def current_user_id():
    # Read from the stored session, so no network call
    session = supabase.auth.get_session()
    return session.user.id if session else None


def add_favorite(team_id):
    # user_id defaults to auth.uid(); the cap trigger rejects a 6th team
    return supabase.table("user_favorites").insert({"team_id": team_id}).execute().data


def remove_favorite(team_id):
    # Filter on user_id too: admins may delete any user's favorites, so
    # without it an admin unfollowing a team would remove it for everyone
    return (
        supabase.table("user_favorites")
        .delete()
        .eq("user_id", current_user_id())
        .eq("team_id", team_id)
        .execute()
        .data
    )
