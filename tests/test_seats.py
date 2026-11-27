"""The key rule (stories S10, S12, S13, S14).

When an event is full, new RSVPs join the waiting list; a cancellation promotes the first person on it.
"""

import threading

import pytest
from conftest import TODAY, YESTERDAY

from lamma import seats
from lamma.db import connect
from lamma.seats import SeatError


# ---------- S10: reserve a seat ----------

def test_reserving_takes_one_seat(world):
    event = world.event(capacity=40)
    result = seats.reserve(world.db, event, world.student("Sara"), TODAY)
    assert result == {"state": "going"}
    assert seats.seats_left(world.db, event) == 39


def test_a_student_cannot_hold_two_places(world):
    event = world.event(capacity=40)
    seats.reserve(world.db, event, world.student("Sara"), TODAY)
    with pytest.raises(SeatError, match="already have a place"):
        seats.reserve(world.db, event, world.student("Sara"), TODAY)
    assert seats.seats_left(world.db, event) == 39


@pytest.mark.parametrize("status", ["pending", "rejected"])
def test_only_approved_events_take_reservations(world, status):
    event = world.event(status=status)
    with pytest.raises(SeatError, match="not open"):
        seats.reserve(world.db, event, world.student("Sara"), TODAY)


def test_past_events_take_no_reservations(world):
    event = world.event(date=YESTERDAY)
    with pytest.raises(SeatError, match="not open"):
        seats.reserve(world.db, event, world.student("Sara"), TODAY)


# ---------- S12: join the waiting list ----------

def test_a_full_event_puts_the_student_on_the_waiting_list(world):
    event = world.event(capacity=2)
    world.seat(event, "Mona", "Karim")
    world.wait(event, "Omar", "Laila")
    result = seats.reserve(world.db, event, world.student("Sara"), TODAY)
    assert result == {"state": "waiting", "position": 3}
    assert seats.seats_left(world.db, event) == 0


def test_joining_the_waiting_list_twice_keeps_the_position(world):
    event = world.event(capacity=1)
    world.seat(event, "Mona")
    world.wait(event, "Sara", "Omar")
    with pytest.raises(SeatError, match="already have a place"):
        seats.reserve(world.db, event, world.student("Sara"), TODAY)
    assert seats.standing(world.db, event, world.student("Sara")) == {"state": "waiting", "position": 1}


# ---------- S13: cancel ----------

def test_cancelling_with_nobody_waiting_frees_the_seat(world):
    event = world.event(capacity=2)
    world.seat(event, "Sara", "Omar")
    promoted = seats.cancel(world.db, event, world.student("Sara"), TODAY)
    assert promoted is None
    assert seats.seats_left(world.db, event) == 1
    assert seats.standing(world.db, event, world.student("Sara")) == {"state": "none"}


def test_leaving_the_waiting_list_moves_everyone_behind_up(world):
    event = world.event(capacity=1)
    world.seat(event, "Mona")
    world.wait(event, "Omar", "Sara", "Laila")
    seats.cancel(world.db, event, world.student("Sara"), TODAY)
    assert seats.standing(world.db, event, world.student("Sara")) == {"state": "none"}
    assert seats.standing(world.db, event, world.student("Laila")) == {"state": "waiting", "position": 2}
    assert seats.seats_left(world.db, event) == 0


def test_cancelling_without_a_place_is_refused(world):
    event = world.event()
    with pytest.raises(SeatError, match="no place"):
        seats.cancel(world.db, event, world.student("Sara"), TODAY)


def test_past_events_cannot_be_changed(world):
    event = world.event(date=YESTERDAY)
    world.seat(event, "Sara")
    with pytest.raises(SeatError, match="no longer be changed"):
        seats.cancel(world.db, event, world.student("Sara"), TODAY)


# ---------- S14: automatic promotion ----------

def test_a_cancellation_promotes_the_first_person_waiting(world):
    event = world.event(capacity=2)
    world.seat(event, "Mona", "Karim")
    world.wait(event, "Sara", "Omar")
    promoted = seats.cancel(world.db, event, world.student("Mona"), TODAY)
    assert promoted == world.student("Sara")
    assert seats.standing(world.db, event, world.student("Sara")) == {"state": "going"}
    assert seats.standing(world.db, event, world.student("Omar")) == {"state": "waiting", "position": 1}
    assert seats.seats_left(world.db, event) == 0


def test_the_promoted_student_gets_a_notice(world):
    event = world.event(capacity=1, title="Line-Follower Race")
    world.seat(event, "Mona")
    world.wait(event, "Sara")
    seats.cancel(world.db, event, world.student("Mona"), TODAY)
    notices = world.db.execute("SELECT text FROM notices WHERE user_id = ?", (world.student("Sara"),)).fetchall()
    assert [n["text"] for n in notices] == ["A seat freed up: you now have a seat at Line-Follower Race."]


def test_two_students_reserving_the_last_seat_at_the_same_moment(world):
    """Exactly one of them gets the seat; the other is first on the waiting list."""
    event = world.event(capacity=1)
    sara, omar = world.student("Sara"), world.student("Omar")
    start = threading.Barrier(2)
    results = {}

    def click(name, user):
        db = connect(world.path)          # each student is a separate request, so a separate connection
        start.wait()
        results[name] = seats.reserve(db, event, user, TODAY)
        db.close()

    threads = [threading.Thread(target=click, args=pair) for pair in (("Sara", sara), ("Omar", omar))]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert sorted(r["state"] for r in results.values()) == ["going", "waiting"]
    assert seats.seats_left(world.db, event) == 0
    assert seats.waiting_count(world.db, event) == 1


def test_seats_left_never_drops_below_zero(world):
    event = world.event(capacity=3)
    for n in range(10):
        seats.reserve(world.db, event, world.student(f"Student {n}"), TODAY)
    assert seats.seats_left(world.db, event) == 0
    assert seats.waiting_count(world.db, event) == 7
