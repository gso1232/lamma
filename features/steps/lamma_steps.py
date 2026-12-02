"""Step definitions: each Gherkin line calls the same functions the pages call."""

import os
import re
from datetime import date, timedelta

from behave import given, then, when

from lamma import checkin, clubs, create_app, events, members, reminders, seats

# ---------- helpers ----------

def names_in(text):
    """ '"Mona" and "Karim"' -> ["Mona", "Karim"] """
    return re.findall(r'"([^"]+)"', text)


def student(context, name):
    if name not in context.students:
        cur = context.db.execute(
            "INSERT INTO users (email, name, role, password_hash) VALUES (?, ?, 'student', 'x')",
            (f"{name.lower().replace(' ', '')}@test.lamma", name),
        )
        context.students[name] = cur.lastrowid
    return context.students[name]


def add_event(context, title, status, capacity=40, room="Hall A", start="12:00", end="14:00"):
    cur = context.db.execute(
        "INSERT INTO events (club_id, title, category, status, requested_at, date, start, end, room, capacity) "
        "VALUES ('robotics', ?, 'Workshop', ?, '2026-11-20 09:00', ?, ?, ?, ?, ?)",
        (title, status, context.event_day, start, end, room, capacity),
    )
    context.events[title] = cur.lastrowid
    context.event = cur.lastrowid
    return cur.lastrowid


def place(context, name, kind):
    context.db.execute("INSERT INTO places (event_id, user_id, kind) VALUES (?, ?, ?)",
                       (context.event, student(context, name), kind))


# ---------- seats and the waiting list (S10, S12, S13, S14) ----------

@given('an approved event "{title}" with {capacity:d} seats')
def step_approved_event(context, title, capacity):
    add_event(context, title, "approved", capacity)


@given('a pending event "{title}" with {capacity:d} seats')
def step_pending_event(context, title, capacity):
    add_event(context, title, "pending", capacity)


@given("the seats are taken by {who}")
def step_seats_taken(context, who):
    for name in names_in(who):
        place(context, name, "seat")


@given("the waiting list is {who}")
def step_waiting_list(context, who):
    for name in names_in(who):
        place(context, name, "waiting")


@given("{count:d} students are on the waiting list")
def step_some_waiting(context, count):
    for number in range(1, count + 1):
        place(context, f"Waiting student {number}", "waiting")


@when('"{name}" reserves a seat')
def step_reserve(context, name):
    try:
        seats.reserve(context.db, context.event, student(context, name), context.today)
    except seats.SeatError as error:
        context.error = str(error)


@when('"{name}" cancels')
def step_cancel(context, name):
    try:
        seats.cancel(context.db, context.event, student(context, name), context.today)
    except seats.SeatError as error:
        context.error = str(error)


@then('"{name}" holds a seat')
def step_holds_seat(context, name):
    assert seats.standing(context.db, context.event, student(context, name)) == {"state": "going"}


@then('"{name}" is number {position:d} on the waiting list')
def step_is_waiting(context, name, position):
    actual = seats.standing(context.db, context.event, student(context, name))
    assert actual == {"state": "waiting", "position": position}, actual


@then('"{name}" has no place on the event')
def step_no_place(context, name):
    assert seats.standing(context.db, context.event, student(context, name)) == {"state": "none"}


@then("the event has {left:d} seat left")
@then("the event has {left:d} seats left")
def step_seats_left(context, left):
    actual = seats.seats_left(context.db, context.event)
    assert actual == left, actual


@then("{count:d} students are still waiting")
def step_still_waiting(context, count):
    actual = seats.waiting_count(context.db, context.event)
    assert actual == count, actual


@then('the request is refused with "{text}"')
def step_refused(context, text):
    assert context.error == text, context.error


@then('"{name}" is told "{text}"')
def step_told(context, name, text):
    rows = context.db.execute("SELECT text FROM notices WHERE user_id = ?", (student(context, name),)).fetchall()
    assert text in [row["text"] for row in rows], [row["text"] for row in rows]


# ---------- create, approve, reject, room clash (S5, S7, S8) ----------

@when('the Robotics admin creates "{title}" in "{room}" from "{start}" to "{end}" with {capacity:d} seats')
def step_create(context, title, room, start, end, capacity):
    form = {"title": title, "date": context.event_day, "start": start, "end": end, "room": room,
            "capacity": str(capacity), "category": "Competition"}
    context.event, context.form_errors = events.create(context.db, "robotics", form, context.today)
    context.created_title = title


@then('the event is saved as "{status}"')
def step_saved_as(context, status):
    actual = events.get(context.db, context.event, context.today)["status"]
    assert actual == status, actual


@then('its reason is "{reason}"')
def step_reason(context, reason):
    assert events.get(context.db, context.event, context.today)["reason"] == reason


@then('students cannot see "{title}"')
def step_cannot_see(context, title):
    assert title not in [e["title"] for e in events.upcoming(context.db, context.today)]


@then('students can see "{title}"')
def step_can_see(context, title):
    assert title in [e["title"] for e in events.upcoming(context.db, context.today)]


@then('the form says "{message}"')
def step_form_says(context, message):
    assert message in context.form_errors.values(), context.form_errors


@then("nothing is saved")
def step_nothing_saved(context):
    assert context.event is None
    assert context.db.execute("SELECT COUNT(*) FROM events").fetchone()[0] == 0


@when("the officer approves it")
def step_approve(context):
    events.approve(context.db, context.event)


@when('the officer rejects it with the reason "{reason}"')
@when('the officer rejects it with the reason ""')
def step_reject(context, reason=""):
    try:
        events.reject(context.db, context.event, reason)
    except events.ReviewError as error:
        context.error = str(error)


@then('the officer is told "{text}"')
def step_officer_told(context, text):
    assert context.error == text, context.error


@given('an approved event "{title}" in "{room}" from "{start}" to "{end}"')
def step_approved_in_room(context, title, room, start, end):
    add_event(context, title, "approved", room=room, start=start, end=end)


@given('a pending event "{title}" in "{room}" from "{start}" to "{end}"')
def step_pending_in_room(context, title, room, start, end):
    add_event(context, title, "pending", room=room, start=start, end=end)


@then('the officer sees {count:d} clash for "{title}"')
def step_clashes(context, count, title):
    event = events.get(context.db, context.events[title], context.today)
    found = events.clashes(context.db, event, context.today)
    assert len(found) == count, [e["title"] for e in found]


# ---------- log in (S1): these steps drive the real pages on the seeded test week ----------

@when('"{email}" logs in with the password "{password}"')
def step_log_in(context, email, password):
    app = create_app({"DATABASE": os.path.join(context.folder, "pages.sqlite"), "TODAY": context.today,
                      "TESTING": True, "CSRF": False})
    context.client = app.test_client()
    context.response = context.client.post("/login", data={"email": email, "password": password})
    context.page = context.client.get("/").get_data(as_text=True)


def menu_of(page):
    start = page.index('class="lm-menu-panel')
    return page[start:page.index("</div>\n</div>", start)]


@then('the menu shows "{item}"')
def step_menu_shows(context, item):
    assert f">{item}</a>" in menu_of(context.page)


@then('the menu does not show "{item}"')
def step_menu_hides(context, item):
    assert f">{item}</a>" not in menu_of(context.page)


@then('the page says "{text}"')
def step_page_says(context, text):
    assert text in context.response.get_data(as_text=True)


@then("nobody is logged in")
def step_nobody(context):
    assert "Not logged in" in context.page


@when('the Robotics admin sets the club description to "{description}"')
def set_robotics_description(context, description):
    update_robotics_description(context, description)


@when('the Robotics admin sets the club description to ""')
def clear_robotics_description(context):
    update_robotics_description(context, "")


def update_robotics_description(context, description):
    db = context.db
    club = db.execute("SELECT tagline FROM clubs WHERE id = 'robotics'").fetchone()
    context.error = None
    try:
        clubs.update_profile(db, "robotics", "robotics", club["tagline"], description)
    except clubs.ProfileError as error:
        context.error = str(error)


@then('the Robotics club description is "{description}"')
def check_robotics_description(context, description):
    assert context.error is None, context.error
    club = context.db.execute("SELECT blurb FROM clubs WHERE id = 'robotics'").fetchone()
    assert club["blurb"] == description


@then('the admin is told "{message}"')
def check_profile_error(context, message):
    assert context.error == message


@given("the event is in {days:d} days")
def set_reminder_day(context, days):
    event = context.db.execute(
        "SELECT date FROM events WHERE id = ?", (context.event,)
    ).fetchone()
    reminder_day = date.fromisoformat(event["date"]) - timedelta(days=days)
    context.reminder_today = reminder_day.isoformat()


@given("the event is tomorrow")
def set_tomorrow(context):
    set_reminder_day(context, 1)


@when('"{name}" opens Lamma')
def open_lamma(context, name):
    context.last_reminders_sent = reminders.send(
        context.db, student(context, name), context.reminder_today
    )


@then('"{name}" has {expected:d} reminders')
def count_reminders(context, name, expected):
    result = context.db.execute(
        "SELECT count(*) FROM notices WHERE user_id = ? AND text LIKE 'Reminder:%'",
        (student(context, name),),
    ).fetchone()
    assert result[0] == expected


@then("the visit queues {expected:d} new reminders")
def count_new_reminders(context, expected):
    assert context.last_reminders_sent == expected


@given('"{name}" asked to join the Robotics club')
def student_has_requested_membership(context, name):
    members.request(context.db, "robotics", student(context, name))


@when('"{name}" asks to join the Robotics club')
def student_requests_membership(context, name):
    context.error = None
    try:
        members.request(context.db, "robotics", student(context, name))
    except members.MemberError as error:
        context.error = str(error)


@when('the Robotics admin accepts "{name}"')
def admin_accepts_membership(context, name):
    members.accept(context.db, "robotics", student(context, name))


@then('"{name}" is a member of the Robotics club')
def student_is_a_member(context, name):
    assert members.status(context.db, "robotics", student(context, name)) == "member"


_TEST_TICKET_KEY = "behave check-in ticket signing key"


def _submit_check_in(context, name):
    db = context.db
    event_id = context.event
    user_id = student(context, name)
    place_id = db.execute(
        "SELECT id FROM places WHERE event_id = ? AND user_id = ?", (event_id, user_id)
    ).fetchone()[0]
    return checkin.check_in(db, event_id, checkin.ticket_code(_TEST_TICKET_KEY, place_id), _TEST_TICKET_KEY)


@given('the admin checked in the ticket of "{name}"')
def given_admin_checked_in(context, name):
    _submit_check_in(context, name)


@when('the admin checks in the ticket of "{name}"')
def when_admin_checks_in(context, name):
    context.checkin_error = None
    try:
        _submit_check_in(context, name)
    except checkin.CheckInError as error:
        context.checkin_error = str(error)


@then('"{name}" is marked as attended')
def then_student_attended(context, name):
    assert context.checkin_error is None, context.checkin_error
    attended = context.db.execute(
        "SELECT attended FROM places WHERE event_id = ? AND user_id = ?",
        (context.event, student(context, name)),
    ).fetchone()[0]
    assert attended == 1


@then('the check-in is refused with "{message}"')
def then_checkin_refused(context, message):
    assert context.checkin_error == message
