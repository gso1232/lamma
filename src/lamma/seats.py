"""The key rule of Lamma (stories S10, S12, S13, S14).

    When an event is full, new RSVPs join the waiting list;
    a cancellation promotes the first person on it.

Decisions the Product Owner made so the rule can be tested:
- A student holds at most one place per event: a seat OR a waiting-list position.
- Free seats never drop below zero, even when two students reserve at the same moment.
- The waiting list is first come, first served. Promotion is automatic.
- Only approved events that have not passed accept reservations or cancellations.

Every function takes the database connection and plain ids, so the rule can be tested
without a web page. The pages only show what these functions return.
"""

from .db import transaction


class SeatError(Exception):
    """The action is refused. str(error) is the message shown to the student."""


def seats_taken(db, event_id):
    return db.execute("SELECT COUNT(*) FROM places WHERE event_id = ? AND kind = 'seat'", (event_id,)).fetchone()[0]


def waiting_count(db, event_id):
    return db.execute("SELECT COUNT(*) FROM places WHERE event_id = ? AND kind = 'waiting'", (event_id,)).fetchone()[0]


def seats_left(db, event_id):
    capacity = db.execute("SELECT capacity FROM events WHERE id = ?", (event_id,)).fetchone()[0]
    return max(0, capacity - seats_taken(db, event_id))


def standing(db, event_id, user_id):
    """Where the student stands on one event: going, waiting (with a position), or none."""
    place = db.execute("SELECT id, kind FROM places WHERE event_id = ? AND user_id = ?", (event_id, user_id)).fetchone()
    if place is None:
        return {"state": "none"}
    if place["kind"] == "seat":
        return {"state": "going"}
    ahead = db.execute(
        "SELECT COUNT(*) FROM places WHERE event_id = ? AND kind = 'waiting' AND id < ?", (event_id, place["id"])
    ).fetchone()[0]
    return {"state": "waiting", "position": ahead + 1}


def _open_event(db, event_id, today, closed_message):
    """Return the event if students may still change their place on it, else refuse."""
    event = db.execute("SELECT * FROM events WHERE id = ?", (event_id,)).fetchone()
    if event is None or event["status"] != "approved" or event["date"] < today:
        raise SeatError(closed_message)
    return event


def reserve(db, event_id, user_id, today):
    """Give the student a seat, or a place on the waiting list when the event is full."""
    with transaction(db):
        event = _open_event(db, event_id, today, "This event is not open for reservations.")
        if standing(db, event_id, user_id)["state"] != "none":
            raise SeatError("You already have a place on this event.")
        kind = "seat" if seats_taken(db, event_id) < event["capacity"] else "waiting"
        db.execute("INSERT INTO places (event_id, user_id, kind) VALUES (?, ?, ?)", (event_id, user_id, kind))
        return standing(db, event_id, user_id)


def cancel(db, event_id, user_id, today):
    """Give up a seat or leave the waiting list.

    When a seat is freed and someone is waiting, the first person in line gets it.
    Returns the id of the promoted student, or None.
    """
    with transaction(db):
        event = _open_event(db, event_id, today, "This event can no longer be changed.")
        place = db.execute(
            "SELECT id, kind FROM places WHERE event_id = ? AND user_id = ?", (event_id, user_id)
        ).fetchone()
        if place is None:
            raise SeatError("You had no place on this event.")
        db.execute("DELETE FROM places WHERE id = ?", (place["id"],))
        if place["kind"] == "waiting":
            return None           # everyone behind moves up by one, because positions are counted
        first = db.execute(
            "SELECT id, user_id FROM places WHERE event_id = ? AND kind = 'waiting' ORDER BY id LIMIT 1", (event_id,)
        ).fetchone()
        if first is None:
            return None
        db.execute("UPDATE places SET kind = 'seat' WHERE id = ?", (first["id"],))
        db.execute("INSERT INTO notices (user_id, text) VALUES (?, ?)",
                   (first["user_id"], f"A seat freed up: you now have a seat at {event['title']}."))
        return first["user_id"]
