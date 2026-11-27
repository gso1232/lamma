"""Creating, approving and rejecting events, and the room-clash rule (S3, S5 to S8)."""

import pytest
from conftest import TODAY, TOMORROW, YESTERDAY

from lamma import events
from lamma.events import ReviewError

GOOD_FORM = {"title": "Arduino Workshop", "date": TOMORROW, "start": "12:00", "end": "14:00",
             "room": "Hall A", "capacity": "40", "category": "Workshop", "description": "Blink an LED."}


def form(**changes):
    return {**GOOD_FORM, **changes}


# ---------- S5: create an event ----------

def test_a_valid_event_is_saved_as_pending(world):
    event_id, errors = events.create(world.db, "robotics", GOOD_FORM, TODAY)
    assert errors == {}
    saved = events.get(world.db, event_id, TODAY)
    assert saved["status"] == "pending"
    assert saved["capacity"] == 40


def test_a_pending_event_is_not_shown_to_students(world):
    events.create(world.db, "robotics", GOOD_FORM, TODAY)
    assert events.upcoming(world.db, TODAY) == []


@pytest.mark.parametrize("capacity", ["0", "-5", "", "many", "2.5"])
def test_capacity_must_be_at_least_one(world, capacity):
    event_id, errors = events.create(world.db, "robotics", form(capacity=capacity), TODAY)
    assert event_id is None
    assert errors == {"capacity": "Capacity must be at least 1"}
    assert events.count_by(world.db, "pending") == 0


def test_a_date_in_the_past_is_refused(world):
    assert events.validate(form(date=YESTERDAY), TODAY) == {"date": "The date has passed"}


def test_an_event_must_end_after_it_starts(world):
    assert events.validate(form(start="14:00", end="14:00"), TODAY) == {"end": "The event must end after it starts"}


def test_an_empty_form_names_every_missing_field(world):
    errors = events.validate({}, TODAY)
    assert set(errors) == {"title", "date", "start", "end", "capacity", "room"}


# ---------- S3: what a club page lists ----------

def test_upcoming_lists_only_approved_future_events_earliest_first(world):
    world.event(title="Later", date="2026-12-05")
    world.event(title="Sooner", date="2026-12-02")
    world.event(title="Still pending", status="pending")
    world.event(title="Ended", date=YESTERDAY)
    assert [e["title"] for e in events.upcoming(world.db, TODAY)] == ["Sooner", "Later"]


def test_seats_left_is_counted_from_the_reservations(world):
    event_id = world.event(capacity=40)
    world.seat(event_id, *[f"Student {n}" for n in range(37)])
    assert events.get(world.db, event_id, TODAY)["left"] == 3


# ---------- S6 and S7: review ----------

def test_pending_events_are_listed_oldest_request_first(world):
    newer = world.event(title="Newer", status="pending")
    older = world.event(title="Older", status="pending")
    world.db.execute("UPDATE events SET requested_at = '2026-11-25 10:00' WHERE id = ?", (newer,))
    world.db.execute("UPDATE events SET requested_at = '2026-11-24 10:00' WHERE id = ?", (older,))
    world.event(title="Approved already")
    assert [e["title"] for e in events.pending(world.db, TODAY)] == ["Older", "Newer"]


def test_approving_publishes_the_event(world):
    event_id = world.event(status="pending")
    events.approve(world.db, event_id)
    assert [e["id"] for e in events.upcoming(world.db, TODAY)] == [event_id]


def test_rejecting_without_a_reason_is_refused(world):
    event_id = world.event(status="pending")
    with pytest.raises(ReviewError, match="A reason is required"):
        events.reject(world.db, event_id, "   ")
    assert events.get(world.db, event_id, TODAY)["status"] == "pending"


def test_rejecting_with_a_reason_keeps_the_reason(world):
    event_id = world.event(status="pending")
    events.reject(world.db, event_id, "Room unavailable")
    saved = events.get(world.db, event_id, TODAY)
    assert (saved["status"], saved["reason"]) == ("rejected", "Room unavailable")


def test_an_event_is_reviewed_only_once(world):
    event_id = world.event(status="approved")
    with pytest.raises(ReviewError, match="not waiting"):
        events.reject(world.db, event_id, "Too late")


# ---------- S8: room clash ----------

def test_overlapping_events_in_the_same_room_clash(world):
    booked = world.event(title="Booked", start="12:00", end="14:00", room="Hall A")
    asked = world.event(title="Asked", status="pending", start="13:00", end="15:00", room="Hall A")
    found = events.clashes(world.db, events.get(world.db, asked, TODAY), TODAY)
    assert [e["id"] for e in found] == [booked]


def test_touching_times_do_not_clash(world):
    world.event(start="12:00", end="14:00", room="Hall A")
    asked = world.event(status="pending", start="14:00", end="16:00", room="Hall A")
    assert events.clashes(world.db, events.get(world.db, asked, TODAY), TODAY) == []


def test_another_room_or_another_day_does_not_clash(world):
    world.event(start="12:00", end="14:00", room="Hall B")
    world.event(start="12:00", end="14:00", room="Hall A", date="2026-12-09")
    asked = world.event(status="pending", start="12:00", end="14:00", room="Hall A")
    assert events.clashes(world.db, events.get(world.db, asked, TODAY), TODAY) == []


def test_a_rejected_event_no_longer_blocks_the_room(world):
    world.event(status="rejected", start="12:00", end="14:00", room="Hall A")
    asked = world.event(status="pending", start="12:00", end="14:00", room="Hall A")
    assert events.clashes(world.db, events.get(world.db, asked, TODAY), TODAY) == []


# ---------- S15 and S16 ----------

def test_attendees_are_listed_in_order(world):
    event_id = world.event(capacity=2)
    world.seat(event_id, "Mona", "Karim")
    world.wait(event_id, "Sara", "Omar")
    assert events.attendees(world.db, event_id) == (["Mona", "Karim"], ["Sara", "Omar"])


def test_my_events_shows_where_i_stand(world):
    going = world.event(title="Going", capacity=5, date="2026-12-02")
    waiting = world.event(title="Waiting", capacity=1, date="2026-12-03")
    world.event(title="Not mine")
    world.seat(going, "Sara")
    world.seat(waiting, "Mona")
    world.wait(waiting, "Omar", "Laila", "Sara")
    rows = events.mine(world.db, world.student("Sara"), TODAY)
    assert [(e["title"], e["standing"]) for e in rows] == [
        ("Going", {"state": "going"}),
        ("Waiting", {"state": "waiting", "position": 3}),
    ]
