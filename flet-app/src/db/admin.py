import flet as ft

from supabase_client import supabase

_ROLE_KEY = "is_admin"


def is_admin():
    return bool(supabase.rpc("is_admin").execute().data)


def current_is_admin():
    # Asks the database once per session, then reuses the answer. This only
    # decides what the UI shows; RLS and the admin_* functions still check.
    store = ft.context.page.session.store
    if not store.contains_key(_ROLE_KEY):
        store.set(_ROLE_KEY, is_admin())
    return store.get(_ROLE_KEY)


def forget_role():
    # Call when nobody is signed in, so the next user's role is looked up fresh
    store = ft.context.page.session.store
    if store.contains_key(_ROLE_KEY):
        store.remove(_ROLE_KEY)


def list_users():
    # Admins see every profile via RLS; members only see their own
    return (
        supabase.table("profiles")
        .select("id, username, role, created_at")
        .order("created_at")
        .execute()
        .data
    )


def set_role(user_id, role):
    supabase.rpc("admin_set_role", {"target_user": user_id, "new_role": role}).execute()


def delete_user(user_id):
    supabase.rpc("admin_delete_user", {"target_user": user_id}).execute()
