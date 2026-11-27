"""Shared test helpers: an empty database in a temp file, and small builders for test rows."""

import pytest

from lamma.db import connect, create_tables

TODAY = "2026-12-01"
TOMORROW = "2026-12-02"
YESTERDAY = "2026-11-30"


class World:
    """A tiny builder so each test reads like its Gherkin scenario."""

    def __init__(self, path):
        self.path = str(path)
        self.db = connect(self.path)
        create_tables(self.db)
        self.db.execute(
            "INSERT INTO clubs (id, name, short, tagline, kind, room, color, blurb) "
            "VALUES ('robotics', 'Robotics Club', 'Robotics', 'Things that move', 'Engineering', 'Lab 3', 1, '')"
        )
        self.users = {}

    def student(self, name):
        """Return the id of the test student called `name`, creating them the first time."""
        if name not in self.users:
            cur = self.db.execute(
                "INSERT INTO users (email, name, role, password_hash) VALUES (?, ?, 'student', 'x')",
                (f"{name.lower()}@test.lamma", name),
            )
            self.users[name] = cur.lastrowid
        return self.users[name]

    def event(self, capacity=2, status="approved", date=TOMORROW, start="12:00", end="14:00", room="Hall A",
              title="Arduino Workshop"):
        cur = self.db.execute(
            "INSERT INTO events (club_id, title, category, status, requested_at, date, start, end, room, capacity) "
            "VALUES ('robotics', ?, 'Workshop', ?, '2026-11-20 09:00', ?, ?, ?, ?, ?)",
            (title, status, date, start, end, room, capacity),
        )
        return cur.lastrowid

    def seat(self, event_id, *names):
        for name in names:
            self.db.execute("INSERT INTO places (event_id, user_id, kind) VALUES (?, ?, 'seat')",
                            (event_id, self.student(name)))

    def wait(self, event_id, *names):
        for name in names:
            self.db.execute("INSERT INTO places (event_id, user_id, kind) VALUES (?, ?, 'waiting')",
                            (event_id, self.student(name)))


@pytest.fixture
def world(tmp_path):
    w = World(tmp_path / "test.sqlite")
    yield w
    w.db.close()
