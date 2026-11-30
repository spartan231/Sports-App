from types import SimpleNamespace


class FakeQuery:
    """Stands in for a supabase query builder: records every chained call."""

    def __init__(self, calls, data):
        self.calls = calls
        self.data = data

    def __getattr__(self, name):
        def method(*args, **kwargs):
            self.calls.append((name, *args))
            return self
        return method

    def execute(self):
        return SimpleNamespace(data=self.data)


class FakeSupabase:
    """Records table() queries and rpc() calls instead of hitting the database."""

    def __init__(self, user_id="user-1", data=None):
        self.calls = []
        self.data = data if data is not None else []
        session = SimpleNamespace(user=SimpleNamespace(id=user_id)) if user_id else None
        self.auth = SimpleNamespace(get_session=lambda: session)

    def table(self, name):
        self.calls.append(("table", name))
        return FakeQuery(self.calls, self.data)

    def rpc(self, name, params=None):
        self.calls.append(("rpc", name, params))
        return FakeQuery(self.calls, self.data)
