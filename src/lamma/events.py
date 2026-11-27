"""Events: reading them for the pages, and the create / approve / reject rules (S3, S5 to S9, S15, S16)."""

from datetime import datetime

from . import seats
from .db import transaction

EVENT_SQL = """
    SELECT e.*, c.name AS club_name, c.short AS club_short, c.color AS club_color,
           (SELECT COUNT(*) FROM places p WHERE p.event_id = e.id AND p.kind = 'seat')    AS taken,
           (SELECT COUNT(*) FROM places p WHERE p.event_id = e.id AND p.kind = 'waiting') AS waiting
    FROM events e JOIN clubs c ON c.id = e.club_id
"""
BY_TIME = " ORDER BY e.date, e.start"


def minutes(clock):
    """ "14:30" -> 870 """
    return int(clock[:2]) * 60 + int(clock[3:])


def _shape(row, today):
    """Turn a database row into the dictionary the pages use."""
    event = dict(row)
    event["left"] = max(0, event["capacity"] - event["taken"])
    event["duration"] = minutes(event["end"]) - minutes(event["start"])
    event["past"] = event["date"] < today
    return event


def _all(db, today, where="", args=(), order=BY_TIME):
    return [_shape(row, today) for row in db.execute(EVENT_SQL + where + order, args)]


def get(db, event_id, today):
    rows = _all(db, today, " WHERE e.id = ?", (event_id,))
    return rows[0] if rows else None


def upcoming(db, today, club_id=None):
    """Approved events that have not passed, earliest first (S3)."""
    if club_id:
        return _all(db, today, " WHERE e.status = 'approved' AND e.date >= ? AND e.club_id = ?", (today, club_id))
    return _all(db, today, " WHERE e.status = 'approved' AND e.date >= ?", (today,))


def pending(db, today):
    """Events waiting for approval, oldest request first (S6)."""
    return _all(db, today, " WHERE e.status = 'pending'", order=" ORDER BY e.requested_at")


def count_by(db, status):
    return db.execute("SELECT COUNT(*) FROM events WHERE status = ?", (status,)).fetchone()[0]


def for_club(db, club_id, today):
    """Every event of one club, whatever its status (S9)."""
    return _all(db, today, " WHERE e.club_id = ?", (club_id,))


def mine(db, user_id, today):
    """The student's upcoming events, each with where they stand on it (S16)."""
    rows = _all(
        db, today,
        " WHERE e.status = 'approved' AND e.date >= ? AND e.id IN (SELECT event_id FROM places WHERE user_id = ?)",
        (today, user_id),
    )
    for event in rows:
        event["standing"] = seats.standing(db, event["id"], user_id)
    return rows


def attendees(db, event_id):
    """Who is coming and who is waiting, in order (S15)."""
    rows = db.execute(
        "SELECT u.name, p.kind FROM places p JOIN users u ON u.id = p.user_id WHERE p.event_id = ? ORDER BY p.id",
        (event_id,),
    ).fetchall()
    return ([r["name"] for r in rows if r["kind"] == "seat"], [r["name"] for r in rows if r["kind"] == "waiting"])


def clashes(db, event, today):
    """Other events in the same room on the same day whose times overlap (S8).

    An event ending at 14:00 and one starting at 14:00 do not clash.
    """
    others = _all(
        db, today,
        " WHERE e.id != ? AND e.status != 'rejected' AND e.room = ? AND e.date = ?",
        (event["id"], event["room"], event["date"]),
    )
    return [o for o in others
            if minutes(o["start"]) < minutes(event["end"]) and minutes(event["start"]) < minutes(o["end"])]


# ---------- create (S5) ----------

def validate(form, today):
    """Check a new-event form. Returns {field: message}; empty when everything is fine."""
    errors = {}
    if not (form.get("title") or "").strip():
        errors["title"] = "A title is required"
    date = form.get("date") or ""
    if not date:
        errors["date"] = "Choose a date"
    elif date < today:
        errors["date"] = "The date has passed"
    start, end = form.get("start") or "", form.get("end") or ""
    if not start:
        errors["start"] = "Choose a start time"
    if not end:
        errors["end"] = "Choose an end time"
    elif start and minutes(end) <= minutes(start):
        errors["end"] = "The event must end after it starts"
    capacity = (form.get("capacity") or "").strip()
    if not capacity.isdigit() or int(capacity) < 1:
        errors["capacity"] = "Capacity must be at least 1"
    if not form.get("room"):
        errors["room"] = "Choose a room"
    return errors


def create(db, club_id, form, today, now=None):
    """Save a new event as Pending. Returns (event id, {}) or (None, errors)."""
    errors = validate(form, today)
    if errors:
        return None, errors
    stamp = (now or datetime.now()).strftime("%Y-%m-%d %H:%M")
    cur = db.execute(
        "INSERT INTO events (club_id, title, category, status, requested_at, date, start, end, room, capacity, "
        "description) VALUES (?, ?, ?, 'pending', ?, ?, ?, ?, ?, ?, ?)",
        (club_id, form["title"].strip(), form.get("category") or "Workshop", stamp, form["date"], form["start"],
         form["end"], form["room"], int(form["capacity"]), (form.get("description") or "").strip()),
    )
    return cur.lastrowid, {}


# ---------- approve / reject (S7) ----------

class ReviewError(Exception):
    """The officer's decision is refused. str(error) is the message shown."""


def approve(db, event_id):
    with transaction(db):
        changed = db.execute(
            "UPDATE events SET status = 'approved', reason = '' WHERE id = ? AND status = 'pending'", (event_id,)
        ).rowcount
    if not changed:
        raise ReviewError("This event is not waiting for approval.")


def reject(db, event_id, reason):
    reason = (reason or "").strip()
    if not reason:
        raise ReviewError("A reason is required")
    with transaction(db):
        changed = db.execute(
            "UPDATE events SET status = 'rejected', reason = ? WHERE id = ? AND status = 'pending'", (reason, event_id)
        ).rowcount
    if not changed:
        raise ReviewError("This event is not waiting for approval.")
