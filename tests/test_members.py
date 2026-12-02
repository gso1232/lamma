import pytest

from lamma import members
from lamma.members import MemberError


def test_a_student_can_ask_to_join_a_club(world):
    sara = world.student("Sara")

    assert members.status(world.db, "robotics", sara) == "none"
    members.request(world.db, "robotics", sara)

    assert members.status(world.db, "robotics", sara) == "requested"


def test_a_student_can_only_ask_to_join_once(world):
    sara = world.student("Sara")
    members.request(world.db, "robotics", sara)

    with pytest.raises(MemberError, match=r"You already asked to join this club\."):
        members.request(world.db, "robotics", sara)

    assert members.status(world.db, "robotics", sara) == "requested"


def test_an_admin_can_accept_a_request(world):
    sara = world.student("Sara")
    members.request(world.db, "robotics", sara)

    members.accept(world.db, "robotics", sara)

    assert members.status(world.db, "robotics", sara) == "member"
    assert members.requests(world.db, "robotics") == []
    assert [student["name"] for student in members.members(world.db, "robotics")] == ["Sara"]


def test_an_admin_cannot_accept_without_a_pending_request(world):
    sara = world.student("Sara")

    with pytest.raises(MemberError, match=r"There is no request from this student\."):
        members.accept(world.db, "robotics", sara)

    members.request(world.db, "robotics", sara)
    members.accept(world.db, "robotics", sara)

    with pytest.raises(MemberError, match=r"There is no request from this student\."):
        members.accept(world.db, "robotics", sara)


def test_club_lists_use_request_order(world):
    omar = world.student("Omar")
    sara = world.student("Sara")
    members.request(world.db, "robotics", omar)
    members.request(world.db, "robotics", sara)

    assert [student["name"] for student in members.requests(world.db, "robotics")] == [
        "Omar",
        "Sara",
    ]
    members.accept(world.db, "robotics", sara)
    members.accept(world.db, "robotics", omar)

    assert [student["name"] for student in members.members(world.db, "robotics")] == [
        "Omar",
        "Sara",
    ]
