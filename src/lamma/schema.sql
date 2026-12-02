-- Lamma database. Test data only: no real student records are ever stored here.

DROP TABLE IF EXISTS meta;
DROP TABLE IF EXISTS notices;
DROP TABLE IF EXISTS places;
DROP TABLE IF EXISTS events;
DROP TABLE IF EXISTS memberships;
DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS clubs;

CREATE TABLE clubs (
    id       TEXT PRIMARY KEY,          -- short slug, e.g. "robotics"
    name     TEXT NOT NULL,
    short    TEXT NOT NULL,
    tagline  TEXT NOT NULL,
    kind     TEXT NOT NULL,
    room     TEXT NOT NULL,
    color    INTEGER NOT NULL,          -- 1..6, picks the club colour from the UI kit
    blurb    TEXT NOT NULL,
    photo    TEXT                       -- file name in static/photos, or NULL
);

CREATE TABLE users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    email         TEXT NOT NULL UNIQUE,
    name          TEXT NOT NULL,
    role          TEXT NOT NULL CHECK (role IN ('student', 'admin', 'officer')),
    club_id       TEXT REFERENCES clubs (id),   -- only for club admins
    password_hash TEXT NOT NULL
);

CREATE TABLE events (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    club_id      TEXT NOT NULL REFERENCES clubs (id),
    title        TEXT NOT NULL,
    category     TEXT NOT NULL,
    status       TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'approved', 'rejected')),
    reason       TEXT NOT NULL DEFAULT '',      -- why it was rejected
    requested_at TEXT NOT NULL,                 -- "YYYY-MM-DD HH:MM"
    date         TEXT NOT NULL,                 -- "YYYY-MM-DD"
    start        TEXT NOT NULL,                 -- "HH:MM"
    end          TEXT NOT NULL,
    room         TEXT NOT NULL,
    capacity     INTEGER NOT NULL CHECK (capacity >= 1),
    description  TEXT NOT NULL DEFAULT '',
    photo        TEXT
);

-- One row per student per event: either a seat or a place on the waiting list.
-- UNIQUE (event_id, user_id) is the "one place per student" rule.
-- The waiting list is ordered by id: whoever joined first has the smallest id.
CREATE TABLE places (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    event_id INTEGER NOT NULL REFERENCES events (id),
    user_id  INTEGER NOT NULL REFERENCES users (id),
    kind     TEXT NOT NULL CHECK (kind IN ('seat', 'waiting')),
    reminded INTEGER NOT NULL DEFAULT 0,
    attended INTEGER NOT NULL DEFAULT 0,
    UNIQUE (event_id, user_id)
);

CREATE TABLE memberships (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    club_id TEXT NOT NULL REFERENCES clubs (id),
    user_id INTEGER NOT NULL REFERENCES users (id),
    status TEXT NOT NULL DEFAULT 'requested' CHECK (status IN ('requested', 'member')),
    UNIQUE (club_id, user_id)
);

-- Small facts about the database itself, e.g. the day the test week was loaded for.
CREATE TABLE meta (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

-- Messages shown once on the user's next page (S17: "you were promoted").
CREATE TABLE notices (
    id      INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users (id),
    text    TEXT NOT NULL
);
