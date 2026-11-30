from types import SimpleNamespace

import pytest
from flet.messaging.session_store import SessionStore

from admin_users import _joined_label
from db import admin


@pytest.fixture
def store(monkeypatch):
    # Stand in for ft.context.page.session.store outside a running app
    session_store = SessionStore()
    page = SimpleNamespace(session=SimpleNamespace(store=session_store))
    monkeypatch.setattr(admin, "ft", SimpleNamespace(context=SimpleNamespace(page=page)))
    return session_store


@pytest.fixture
def rpc_calls(monkeypatch):
    calls = []

    def fake_is_admin():
        calls.append(1)
        return True

    monkeypatch.setattr(admin, "is_admin", fake_is_admin)
    return calls


def test_role_is_looked_up_once_per_session(store, rpc_calls):
    assert admin.current_is_admin() is True
    assert admin.current_is_admin() is True
    assert len(rpc_calls) == 1


def test_forget_role_makes_the_next_check_ask_again(store, rpc_calls):
    admin.current_is_admin()
    admin.forget_role()
    admin.current_is_admin()
    assert len(rpc_calls) == 2


def test_forget_role_when_nothing_is_cached(store):
    # route_change calls this on every signed-out page load
    admin.forget_role()


def test_joined_label_formats_the_date():
    # Midday UTC stays on Nov 1 in every timezone from UTC-11 to UTC+11
    assert _joined_label("2026-11-01T12:00:00+00:00") == "Joined Nov 01, 2026"


def test_joined_label_ignores_bad_dates():
    assert _joined_label("not a date") == ""
