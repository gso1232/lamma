"""Check-in tests using Lamma's event and reservation fixtures."""

import pytest
from conftest import TODAY

from lamma import checkin, seats

SECRET = "test ticket signing key"


def _place(world, event_id, name):
    return world.db.execute(
        "SELECT id, attended FROM places WHERE event_id = ? AND user_id = ?",
        (event_id, world.student(name)),
    ).fetchone()


def _code(world, event_id, name):
    return checkin.ticket_code(SECRET, _place(world, event_id, name)["id"])


def test_ticket_code_is_deterministic(world):
    event_id = world.event()
    world.seat(event_id, "Sara")
    place_id = _place(world, event_id, "Sara")["id"]

    code = checkin.ticket_code(SECRET, place_id)

    assert code == checkin.ticket_code(SECRET.encode(), place_id)
    assert code != checkin.ticket_code("another test key", place_id)
    assert len(code) == 8
    assert code == code.upper()


def test_confirmed_student_can_be_checked_in(world):
    event_id = world.event()
    world.seat(event_id, "Sara")
    code = checkin.student_ticket(world.db, event_id, world.student("Sara"), SECRET)

    assert code == _code(world, event_id, "Sara")
    assert checkin.attendees(world.db, event_id) == []
    assert checkin.check_in(world.db, event_id, code, SECRET) == "Sara"
    assert _place(world, event_id, "Sara")["attended"] == 1
    assert checkin.attendees(world.db, event_id) == ["Sara"]


def test_ticket_works_only_once(world):
    event_id = world.event()
    world.seat(event_id, "Sara")
    code = _code(world, event_id, "Sara")
    checkin.check_in(world.db, event_id, code, SECRET)

    with pytest.raises(checkin.CheckInError, match="^Already checked in$"):
        checkin.check_in(world.db, event_id, code, SECRET)


def test_ticket_for_another_event_is_refused(world):
    first_id = world.event(title="Arduino Workshop")
    second_id = world.event(title="Debate Night")
    world.seat(first_id, "Sara")
    world.seat(second_id, "Omar")

    with pytest.raises(checkin.CheckInError, match="^Not valid for this event$"):
        checkin.check_in(world.db, first_id, _code(world, second_id, "Omar"), SECRET)
    assert _place(world, first_id, "Sara")["attended"] == 0
    assert _place(world, second_id, "Omar")["attended"] == 0


def test_waitlisted_student_has_no_valid_ticket(world):
    event_id = world.event()
    world.wait(event_id, "Sara")
    ticket = checkin.student_ticket(world.db, event_id, world.student("Sara"), SECRET)

    assert ticket is None
    with pytest.raises(checkin.CheckInError, match="^Not valid for this event$"):
        checkin.check_in(world.db, event_id, _code(world, event_id, "Sara"), SECRET)


@pytest.mark.parametrize("code", ["", "   ", "00000000", "invalid"])
def test_invalid_ticket_code_is_refused(world, code):
    event_id = world.event()
    world.seat(event_id, "Sara")

    with pytest.raises(checkin.CheckInError, match="^Not valid for this event$"):
        checkin.check_in(world.db, event_id, code, SECRET)


def test_lowercase_code_with_spaces_is_accepted(world):
    event_id = world.event()
    world.seat(event_id, "Sara")
    code = _code(world, event_id, "Sara").lower()

    assert checkin.check_in(world.db, event_id, f"  {code}  ", SECRET) == "Sara"


def test_promoted_student_can_use_their_original_place_code(world):
    event_id = world.event(capacity=1)
    world.seat(event_id, "Sara")
    world.wait(event_id, "Omar")
    place_id = _place(world, event_id, "Omar")["id"]
    code = _code(world, event_id, "Omar")

    seats.cancel(world.db, event_id, world.student("Sara"), TODAY)

    assert _place(world, event_id, "Omar")["id"] == place_id
    ticket = checkin.student_ticket(world.db, event_id, world.student("Omar"), SECRET)
    assert ticket == code
    assert checkin.check_in(world.db, event_id, code, SECRET) == "Omar"
