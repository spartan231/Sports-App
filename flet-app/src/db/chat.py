from supabase_client import supabase

FIELDS = "id, user_id, username, body, created_at"
MAX_LENGTH = 500


def recent_messages(limit=50):
    # Newest first from the database, returned oldest first for display
    rows = (
        supabase.table("chat_feed")
        .select(FIELDS)
        .order("id", desc=True)
        .limit(limit)
        .execute()
        .data
    )
    return list(reversed(rows))


def send_message(body):
    # user_id defaults to auth.uid(); RLS rejects posting as someone else
    body = body.strip()
    if not body:
        return None
    return supabase.table("chat_messages").insert({"body": body[:MAX_LENGTH]}).execute().data


def delete_message(message_id):
    # RLS allows your own messages, or any message for admins
    return supabase.table("chat_messages").delete().eq("id", message_id).execute().data


def current_user_id():
    user = supabase.auth.get_user()
    return user.user.id if user else None
