"""The pages, driven like a browser would, on the seeded test week (S1 to S16 end to end)."""

import re
from datetime import date, timedelta

import pytest
from flask import url_for

from lamma import create_app
from lamma.db import get_db

PASSWORD = "lamma123"
SARA, OMAR = "sara.student@test.lamma", "omar.student@test.lamma"
ADMIN, OFFICER = "admin.robotics@test.lamma", "officer@test.lamma"
DEBATE_ADMIN = "admin.debate@test.lamma"
# ids of seeded events, in the order of seed.EVENTS
ARDUINO, RACE, NIGHTWALK, FOODBANK, DRONES, MUN = 1, 2, 4, 7, 10, 12


@pytest.fixture
def app(tmp_path):
    return create_app({"DATABASE": str(tmp_path / "pages.sqlite"), "TODAY": "2026-11-30", "TESTING": True,
                       "CSRF": False})


@pytest.fixture
def client(app):
    return app.test_client()


def login(client, email, password=PASSWORD):
    return client.post("/login", data={"email": email, "password": password})


def text(response):
    return response.get_data(as_text=True)


# ---------- S1: log in with a role ----------

def test_a_club_admin_sees_new_event_but_not_approvals(client):
    login(client, ADMIN)
    page = text(client.get("/"))
    assert "New event" in page
    assert "Approvals" not in page


def test_a_wrong_password_is_refused(client):
    response = login(client, SARA, "wrong")
    assert response.status_code == 401
    assert "Email or password is incorrect" in text(response)
    assert client.get("/my-events").status_code == 302      # still logged out


@pytest.mark.parametrize("address", ["/my-events", "/events/new", "/my-club", "/approvals"])
def test_role_pages_send_visitors_to_log_in(client, address):
    response = client.get(address)
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_a_student_cannot_open_the_approvals_page(client):
    login(client, SARA)
    assert client.get("/approvals").status_code == 302


def test_only_students_reserve_seats(client):
    login(client, ADMIN)
    assert client.post(f"/events/{FOODBANK}/reserve").status_code == 403


# ---------- S2 and S3: clubs ----------

def test_the_clubs_page_lists_every_club(client):
    page = text(client.get("/clubs"))
    for name in ["Robotics", "Debate", "Photo", "Music", "Chess", "Volunteer"]:
        assert name in page
    assert "6 clubs, one list" in page


def test_a_club_page_shows_approved_upcoming_events_only(client):
    page = text(client.get("/clubs/robotics"))
    assert "Arduino Workshop" in page and "Line-Follower Race" in page
    assert "Drone Basics" not in page                      # still pending
    assert "Freshers" not in text(client.get("/clubs/debate"))   # already ended


def test_an_unknown_club_is_a_404(client):
    assert client.get("/clubs/nope").status_code == 404


# ---------- S10 to S14: seats ----------

def test_reserving_a_seat_shows_it_in_my_events(client):
    login(client, SARA)
    assert "28 seats left" in text(client.get(f"/events/{FOODBANK}/panel"))
    client.post(f"/events/{FOODBANK}/reserve")
    assert "You have a seat" in text(client.get(f"/events/{FOODBANK}/panel"))
    assert "27 seats left" in text(client.get("/events"))
    assert "Food Bank Day" in text(client.get("/my-events"))


def test_a_full_event_offers_the_waiting_list(client):
    login(client, OMAR)
    response = client.post("/events/6/reserve", headers={"X-Requested-With": "fetch"})   # Blitz Tournament is full
    result = response.get_json()
    assert result["messages"] == ["The event is full. You are #2 on the waiting list."]
    assert "#2" in result["panel"] and "Leave the waiting list" in result["panel"]


def test_the_waiting_list_moves_up_and_promotes_by_itself(client):
    """The key rule, watched from Sara's side: #2, then #1, then a seat."""
    login(client, SARA)
    assert "#2" in text(client.get(f"/events/{RACE}/panel"))
    client.post(f"/events/{RACE}/demo-cancel")              # a test student cancels: Omar (first) gets the seat
    assert "#1" in text(client.get(f"/events/{RACE}/panel"))
    client.post(f"/events/{RACE}/demo-cancel")              # another cancels: now Sara is first
    assert "You have a seat" in text(client.get(f"/events/{RACE}/panel"))
    assert "A seat freed up: you now have a seat at Line-Follower Race." in text(client.get("/my-events"))


def test_cancelling_a_seat_gives_it_to_the_next_person(client):
    login(client, SARA)
    client.post(f"/events/{ARDUINO}/cancel")
    assert "Reserve a seat" in text(client.get(f"/events/{ARDUINO}/panel"))
    assert "13 seats left" in text(client.get(f"/events/{ARDUINO}/panel"))


def test_a_pending_event_has_no_public_page(client):
    assert client.get(f"/events/{DRONES}/panel").status_code == 404


# ---------- S5 and S9: the club admin ----------

NEW_EVENT = {"title": "Sumo Robots", "date": "2026-12-09", "start": "12:00", "end": "14:00", "room": "Lab 3",
             "capacity": "18", "category": "Competition", "description": "Push the other robot out."}


def test_a_new_event_is_saved_as_pending_and_hidden_from_students(client):
    login(client, ADMIN)
    response = client.post("/events/new", data=NEW_EVENT, follow_redirects=True)
    page = text(response)
    assert "Sumo Robots is saved as Pending" in page
    assert "Pending" in page
    assert "Sumo Robots" not in text(client.get("/events"))


def test_zero_seats_is_refused_next_to_the_field(client):
    login(client, ADMIN)
    response = client.post("/events/new", data={**NEW_EVENT, "capacity": "0"})
    assert response.status_code == 400
    assert "Capacity must be at least 1" in text(response)
    assert "Sumo Robots" not in text(client.get("/my-club"))


# ---------- S6, S7, S8: Student Affairs ----------

def test_the_officer_sees_pending_events_oldest_first_with_the_clash(client):
    login(client, OFFICER)
    page = text(client.get("/approvals"))
    titles = ("Drone Basics", "Acoustic Night", "Mock Model UN")
    rows = [page.index(f'<span class="t6">{title}</span>') for title in titles]
    assert rows == sorted(rows)
    assert "Hall A is also requested 13:00–15:00 by Mock Model UN" in page


def test_rejecting_needs_a_reason(client):
    login(client, OFFICER)
    page = text(client.post(f"/approvals/{MUN}/reject", data={"reason": ""}, follow_redirects=True))
    assert "A reason is required" in page
    login(client, "admin.debate@test.lamma")
    assert "Rejected" not in text(client.get("/my-club"))


def test_a_rejected_event_shows_its_reason_to_the_club_admin(client):
    login(client, OFFICER)
    client.post(f"/approvals/{MUN}/reject", data={"reason": "Hall A is taken"})
    login(client, "admin.debate@test.lamma")
    assert "Reason: Hall A is taken" in text(client.get("/my-club"))


def test_an_approved_event_appears_on_the_club_page(client):
    login(client, OFFICER)
    page = text(client.post(f"/approvals/{DRONES}/approve", follow_redirects=True))
    assert "Drone Basics is approved and now on the Robotics Club page." in page
    assert "Drone Basics" in text(client.get("/clubs/robotics"))


def test_a_club_admin_cannot_approve_their_own_event(client):
    login(client, ADMIN)
    assert client.post(f"/approvals/{DRONES}/approve").status_code == 403


# ---------- safety nets ----------

def test_a_form_without_its_token_is_refused(tmp_path):
    app = create_app({"DATABASE": str(tmp_path / "csrf.sqlite"), "TODAY": "2026-11-30", "TESTING": True})
    assert app.test_client().post("/login", data={"email": SARA, "password": PASSWORD}).status_code == 400


def test_demo_tools_can_be_switched_off(tmp_path):
    app = create_app({"DATABASE": str(tmp_path / "live.sqlite"), "TODAY": "2026-11-30", "TESTING": True,
                      "CSRF": False, "DEMO_TOOLS": False})
    client = app.test_client()
    assert client.post("/demo/reset").status_code == 404
    assert "Demo · test data" not in text(client.get("/"))


def test_the_demo_week_is_loaded_again_on_a_new_day(tmp_path):
    settings = {"DATABASE": str(tmp_path / "days.sqlite"), "TESTING": True, "CSRF": False}
    monday = create_app({**settings, "TODAY": "2026-11-30"}).test_client()
    login(monday, SARA)
    monday.post(f"/events/{FOODBANK}/reserve")
    assert "27 seats left" in text(monday.get("/events"))
    same_day = create_app({**settings, "TODAY": "2026-11-30"}).test_client()
    assert "27 seats left" in text(same_day.get("/events"))        # same day: nothing is lost
    next_week = create_app({**settings, "TODAY": "2026-12-07"}).test_client()
    page = text(next_week.get("/events"))
    assert "28 seats left" in page and "27 seats left" not in page     # a fresh week, counted from the new day


def test_an_unknown_page_is_a_404(client):
    response = client.get("/nope")
    assert response.status_code == 404
    assert "This page does not exist." in text(response)


def test_club_profile_changes_appear_on_the_public_club_page(client):
    login(client, ADMIN)

    assert client.get("/my-club/profile").status_code == 200
    response = client.post(
        "/my-club/profile",
        data={"tagline": "We build robots", "blurb": "We race robots.", "club_id": "debate"},
        follow_redirects=True,
    )

    assert b"Club profile saved." in response.data
    public_page = client.get("/clubs/robotics")
    assert public_page.status_code == 200
    assert b"We build robots" in public_page.data
    assert b"We race robots." in public_page.data


def test_an_empty_club_profile_is_refused(client):
    login(client, ADMIN)

    response = client.post("/my-club/profile", data={"tagline": "Bad change", "blurb": " "})

    assert b"A description is required" in response.data
    assert b"Bad change" not in client.get("/clubs/robotics").data


def test_a_student_sees_tomorrows_reminder_once(client, monkeypatch):
    with client.application.app_context():
        arduino = get_db().execute(
            "SELECT title, date, start, room FROM events WHERE id = ?",
            (ARDUINO,),
        ).fetchone()
    assert arduino is not None

    # Login may follow a redirect onto a page that takes notices.
    monkeypatch.setitem(client.application.config, "TODAY", arduino["date"])
    login(client, SARA)
    reminder_day = date.fromisoformat(arduino["date"]) - timedelta(days=1)
    monkeypatch.setitem(client.application.config, "TODAY", reminder_day.isoformat())

    expected = (
        f"Reminder: {arduino['title']} is tomorrow at "
        f"{arduino['start']} in {arduino['room']}."
    )
    first_page = client.get("/")
    assert first_page.status_code == 200
    assert expected in first_page.get_data(as_text=True)

    second_page = client.get("/")
    assert second_page.status_code == 200
    assert expected not in second_page.get_data(as_text=True)


def test_a_student_can_join_a_club_and_its_admin_can_accept(client):
    login(client, SARA)
    response = client.post("/clubs/robotics/join", follow_redirects=True)
    assert b"Request sent" in response.data

    login(client, ADMIN)
    with client.application.app_context():
        sara = get_db().execute("SELECT id FROM users WHERE name = 'Sara'").fetchone()["id"]
    accept_url = f"/my-club/members/{sara}/accept"
    response = client.get("/my-club")
    assert accept_url.encode() in response.data

    response = client.post(accept_url, follow_redirects=True)
    page = response.get_data(as_text=True)
    assert accept_url not in page
    _, member_list_id, member_list = page.partition('id="club-members"')
    assert member_list_id
    assert ">Sara</span>" in member_list.split("</ul>", 1)[0]

    login(client, SARA)
    assert b"You are a member" in client.get("/clubs/robotics").data


def test_an_admin_cannot_accept_a_request_for_another_club(client):
    login(client, SARA)
    client.post("/clubs/robotics/join")

    with client.application.app_context():
        sara = get_db().execute("SELECT id FROM users WHERE name = 'Sara'").fetchone()["id"]
    login(client, DEBATE_ADMIN)
    response = client.post(f"/my-club/members/{sara}/accept", follow_redirects=True)
    assert b"There is no request from this student." in response.data

    login(client, SARA)
    assert b"Request sent" in client.get("/clubs/robotics").data


def _arduino_ticket(client):
    login(client, SARA)
    with client.application.test_request_context():
        panel_url = url_for("pages.event_panel", event_id=ARDUINO)
    page = client.get(panel_url)
    assert page.status_code == 200
    code = re.search(
        r"<span\b[^>]*\sdata-ticket-code(?=[\s=>])[^>]*>\s*([0-9A-F]{8})\s*</span>",
        page.get_data(as_text=True),
    )
    assert code is not None
    return code.group(1)


def test_student_ticket_can_be_checked_in(client):
    code = _arduino_ticket(client)
    login(client, ADMIN)
    checkin_url = f"/my-club/check-in/{ARDUINO}"
    assert checkin_url in client.get("/my-club").get_data(as_text=True)

    checked_in = client.post(checkin_url, data={"code": code}, follow_redirects=True)
    assert checked_in.status_code == 200
    assert "Attended" in checked_in.get_data(as_text=True)
    assert "<li>Sara</li>" in checked_in.get_data(as_text=True)

    repeated = client.post(checkin_url, data={"code": code}, follow_redirects=True)
    assert "Already checked in" in repeated.get_data(as_text=True)
    assert repeated.get_data(as_text=True).count("<li>Sara</li>") == 1


def test_check_in_is_limited_to_the_events_own_club(client):
    code = _arduino_ticket(client)
    login(client, DEBATE_ADMIN)
    checkin_url = f"/my-club/check-in/{ARDUINO}"
    assert client.get(checkin_url).status_code == 403
    denied = client.post(checkin_url, data={"code": code})
    assert denied.status_code == 403

    login(client, ADMIN)
    assert "<li>Sara</li>" not in client.get(checkin_url).get_data(as_text=True)
