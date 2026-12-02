"""Ticket codes and attendance for confirmed event seats."""

import hashlib
import hmac
import re

from .db import transaction

_CONFIRMED_SEAT = "p.kind = 'seat'"
_CODE_FORMAT = re.compile(r"[0-9A-F]{8}")


class CheckInError(Exception):
    """A ticket could not be checked in."""


def ticket_code(secret, place_id):
    """Calculate the eight-character code for a place."""
    key = secret.encode() if isinstance(secret, str) else secret
    digest = hmac.new(key, str(place_id).encode("ascii"), hashlib.sha256)
    return digest.hexdigest()[:8].upper()


def student_ticket(db, event_id, user_id, secret):
    """Return the student's code when they hold a confirmed seat."""
    place = db.execute(
        f"SELECT p.id FROM places AS p "
        f"WHERE p.event_id = ? AND p.user_id = ? AND {_CONFIRMED_SEAT}",
        (event_id, user_id),
    ).fetchone()
    return ticket_code(secret, place[0]) if place else None


def check_in(db, event_id, code, secret):
    """Mark a confirmed seat as attended once and return the student's name."""
    code = code.strip().upper()
    if not _CODE_FORMAT.fullmatch(code):
        raise CheckInError("Not valid for this event")

    with transaction(db):
        places = db.execute(
            f"SELECT p.id, u.name FROM places AS p JOIN users AS u ON u.id = p.user_id "
            f"WHERE p.event_id = ? AND {_CONFIRMED_SEAT}",
            (event_id,),
        )
        matches = [
            (place_id, name)
            for place_id, name in places
            if hmac.compare_digest(ticket_code(secret, place_id), code)
        ]
        if len(matches) != 1:
            raise CheckInError("Not valid for this event")

        place_id, name = matches[0]
        updated = db.execute(
            "UPDATE places SET attended = 1 WHERE id = ? AND attended = 0",
            (place_id,),
        )
        if updated.rowcount != 1:
            raise CheckInError("Already checked in")
    return name


def attendees(db, event_id):
    """Return checked-in names in stable display order."""
    rows = db.execute(
        f"SELECT u.name FROM places AS p JOIN users AS u ON u.id = p.user_id "
        f"WHERE p.event_id = ? AND p.attended = 1 AND {_CONFIRMED_SEAT} "
        "ORDER BY u.name COLLATE NOCASE, p.id",
        (event_id,),
    )
    return [row[0] for row in rows]
