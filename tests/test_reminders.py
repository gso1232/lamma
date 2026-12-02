from datetime import date, timedelta

import pytest
from conftest import TODAY, TOMORROW

from lamma import reminders

MESSAGE = "Reminder: Arduino Workshop is tomorrow at 12:00 in Hall A."


def notices(world, name):
    rows = world.db.execute(
        "SELECT text FROM notices WHERE user_id = ?",
        (world.student(name),),
    )
    return [row["text"] for row in rows]


def workshop(world, capacity=2):
    return world.event(
        title="Arduino Workshop",
        date=TOMORROW,
        start="12:00",
        room="Hall A",
        capacity=capacity,
    )


def test_a_seat_holder_is_reminded_the_day_before(world):
    world.seat(workshop(world), "Sara")

    assert reminders.send(world.db, world.student("Sara"), TODAY) == 1
    assert notices(world, "Sara") == [MESSAGE]


def test_repeat_opening_does_not_send_another_reminder(world):
    world.seat(workshop(world), "Sara")
    student_id = world.student("Sara")

    assert reminders.send(world.db, student_id, TODAY) == 1
    assert reminders.send(world.db, student_id, TODAY) == 0
    assert notices(world, "Sara") == [MESSAGE]


@pytest.mark.parametrize("days_ahead", [0, 2])
def test_a_reminder_is_only_sent_for_tomorrow(world, days_ahead):
    event_id = workshop(world)
    world.seat(event_id, "Sara")
    event_date = (date.fromisoformat(TODAY) + timedelta(days=days_ahead)).isoformat()
    world.db.execute("UPDATE events SET date = ? WHERE id = ?", (event_date, event_id))
    world.db.commit()

    assert reminders.send(world.db, world.student("Sara"), TODAY) == 0
    assert notices(world, "Sara") == []


def test_a_waitlisted_student_does_not_receive_a_reminder(world):
    event_id = workshop(world, capacity=1)
    world.seat(event_id, "Omar")
    world.wait(event_id, "Sara")
    student_id = world.student("Sara")

    assert reminders.send(world.db, student_id, TODAY) == 0
    assert notices(world, "Sara") == []


def test_a_pending_event_does_not_send_a_reminder(world):
    event_id = workshop(world)
    world.seat(event_id, "Sara")
    world.db.execute("UPDATE events SET status = 'pending' WHERE id = ?", (event_id,))
    world.db.commit()

    assert reminders.send(world.db, world.student("Sara"), TODAY) == 0
    assert notices(world, "Sara") == []
