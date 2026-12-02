"""Store and approve student requests to join a club."""

from .db import transaction


class MemberError(Exception):
    """A membership request or acceptance could not be completed."""


def status(db, club_id, user_id):
    row = db.execute(
        "SELECT status FROM memberships WHERE club_id = ? AND user_id = ?",
        (club_id, user_id),
    ).fetchone()
    return row["status"] if row is not None else "none"


def request(db, club_id, user_id):
    with transaction(db):
        if status(db, club_id, user_id) != "none":
            raise MemberError("You already asked to join this club.")
        db.execute(
            "INSERT INTO memberships (club_id, user_id) VALUES (?, ?)",
            (club_id, user_id),
        )


def accept(db, club_id, user_id):
    with transaction(db):
        updated = db.execute(
            """
            UPDATE memberships SET status = 'member'
            WHERE club_id = ? AND user_id = ? AND status = 'requested'
            """,
            (club_id, user_id),
        )
        if updated.rowcount != 1:
            raise MemberError("There is no request from this student.")


def requests(db, club_id):
    """Return each pending request with the student ID and display name."""
    return _list_by_status(db, club_id, "requested")


def members(db, club_id):
    """Return each accepted member with the student ID and display name."""
    return _list_by_status(db, club_id, "member")


def _list_by_status(db, club_id, membership_status):
    return db.execute(
        """
        SELECT users.id AS user_id, users.name AS name
        FROM memberships JOIN users ON users.id = memberships.user_id
        WHERE memberships.club_id = ? AND memberships.status = ?
        ORDER BY memberships.id
        """,
        (club_id, membership_status),
    ).fetchall()
