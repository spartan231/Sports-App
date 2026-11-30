import pytest

from db import favorites, games
from fakes import FakeSupabase


@pytest.fixture
def fake(monkeypatch):
    client = FakeSupabase(user_id="user-1", data=[{"teams": {"id": 7}}])
    monkeypatch.setattr(favorites, "supabase", client)
    monkeypatch.setattr(games, "supabase", client)
    return client


def test_current_user_id_reads_the_session(fake):
    assert favorites.current_user_id() == "user-1"


def test_current_user_id_is_none_when_signed_out(monkeypatch):
    monkeypatch.setattr(favorites, "supabase", FakeSupabase(user_id=None))
    assert favorites.current_user_id() is None


def test_remove_favorite_only_touches_the_callers_row(fake):
    # Admins may delete any user's favorites, so without the user_id
    # filter an admin unfollowing a team would remove it for everyone
    favorites.remove_favorite(7)
    assert ("delete",) in fake.calls
    assert ("eq", "user_id", "user-1") in fake.calls
    assert ("eq", "team_id", 7) in fake.calls


def test_followed_teams_only_returns_the_callers_teams(fake):
    assert games.followed_teams() == [{"id": 7}]
    assert ("eq", "user_id", "user-1") in fake.calls
