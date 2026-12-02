from datetime import date, timedelta

from .db import transaction


def send(db, user_id, today):
    """Queue tomorrow's event reminders for a student's confirmed places."""
    tomorrow = (date.fromisoformat(today) + timedelta(days=1)).isoformat()

    with transaction(db):
        places = db.execute(
            """
            SELECT p.id, e.title, e.start, e.room
            FROM places AS p
            JOIN events AS e ON e.id = p.event_id
            WHERE p.user_id = ?
              AND p.kind = 'seat'
              AND p.reminded = 0
              AND e.status = 'approved'
              AND e.date = ?
            ORDER BY p.id
            """,
            (user_id, tomorrow),
        ).fetchall()

        for place in places:
            message = (
                f"Reminder: {place['title']} is tomorrow at "
                f"{place['start']} in {place['room']}."
            )
            db.execute(
                "INSERT INTO notices (user_id, text) VALUES (?, ?)",
                (user_id, message),
            )
            db.execute("UPDATE places SET reminded = 1 WHERE id = ?", (place["id"],))

    return len(places)
