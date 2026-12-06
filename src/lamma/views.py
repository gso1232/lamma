"""The pages. Each view reads from events.py / seats.py and hands the result to a template.

The rules themselves live in seats.py and events.py; nothing here decides who gets a seat.
"""

from flask import Blueprint, abort, current_app, flash, g, jsonify, redirect, render_template, request, session, url_for

from . import auth, checkin, events, members, reminders, seats, ui
from . import clubs as club_rules
from .db import get_db, today
from .seed import CATEGORIES, ROOMS, TEST_PASSWORD

pages = Blueprint("pages", __name__)

DEMO_ACCOUNTS = [
    ("sara.student@test.lamma", "Student (Sara)"),
    ("omar.student@test.lamma", "Student (Omar)"),
    ("admin.robotics@test.lamma", "Club admin"),
    ("officer@test.lamma", "Student Affairs"),
]
# (name, role now, role in Sprints 0-2 when it was different). Roles rotated at Sprint 3.
TEAM = [
    ("Mohamed Samy", "CI-CD", "Product Owner, Sprints 0-2"),
    ("Hamza Khaled", "Developer", "Scrum Master, Sprints 0-2"),
    ("Sami Mohamed", "Scrum Master", "From Sprint 3"),
    ("Ahmed Abdelhaleem", "Product Owner", "From Sprint 3"),
    ("Zeyad Ali", "Developer", ""),
]


def take_notices():
    """Messages waiting for the logged-in user (S17). Each one is shown once."""
    if g.user is None:
        return []
    db = get_db()
    if g.user["role"] == "student":
        reminders.send(db, g.user["id"], today())
    rows = db.execute("SELECT id, text FROM notices WHERE user_id = ? ORDER BY id", (g.user["id"],)).fetchall()
    db.execute("DELETE FROM notices WHERE user_id = ?", (g.user["id"],))
    return [row["text"] for row in rows]


@pages.app_context_processor
def shared():
    """Values every template needs."""
    return {
        "user": g.get("user"),
        "menu": auth.menu_items(g.get("user")),
        "today": today(),
        "team": TEAM,
        "take_notices": take_notices,
        "demo": current_app.config["DEMO_TOOLS"],
        "demo_accounts": DEMO_ACCOUNTS,
        "test_password": TEST_PASSWORD,
    }


def all_clubs():
    return get_db().execute("SELECT * FROM clubs ORDER BY rowid").fetchall()


def get_club(club_id):
    club = get_db().execute("SELECT * FROM clubs WHERE id = ?", (club_id,)).fetchone()
    if club is None:
        abort(404)
    return club


def get_event(event_id):
    event = events.get(get_db(), event_id, today())
    if event is None:
        abort(404)
    return event


def my_standing(event):
    """Where the logged-in student stands on this event; None for visitors, admins and officers."""
    if g.user is None or g.user["role"] != "student":
        return None
    return seats.standing(get_db(), event["id"], g.user["id"])


def visible(event):
    """Students and visitors only ever see approved events."""
    return event["status"] == "approved"


# ---------------------------------------------------------------- home, clubs (S2, S3)

@pages.route("/")
def home():
    upcoming = events.upcoming(get_db(), today())
    return render_template("home.html", next_events=upcoming[:6], total=len(upcoming))


@pages.route("/clubs")
def clubs():
    db = get_db()
    counts = {club["id"]: len(events.upcoming(db, today(), club["id"])) for club in all_clubs()}
    return render_template("clubs.html", clubs=all_clubs(), counts=counts)


@pages.route("/clubs/<club_id>")
def club(club_id):
    the_club = get_club(club_id)
    membership_status = None
    if g.user is not None and g.user["role"] == "student":
        membership_status = members.status(get_db(), the_club["id"], g.user["id"])
    upcoming = events.upcoming(get_db(), today(), club_id)
    days = ui.week(today())
    return render_template(
        "club.html", club=the_club, upcoming=upcoming, days=days,
        this_week=[e for e in upcoming if e["date"] in days],
        reserved=sum(e["taken"] for e in upcoming),
        categories=sorted({e["category"] for e in upcoming}),
        standing={e["id"]: my_standing(e) for e in upcoming},
        membership_club_id=the_club["id"], membership_status=membership_status,
    )


@pages.route("/clubs/<club_id>/join", methods=["POST"])
@auth.role_required("student")
def join_club(club_id):
    db = get_db()
    if db.execute("SELECT id FROM clubs WHERE id = ?", (club_id,)).fetchone() is None:
        abort(404)

    try:
        members.request(db, club_id, g.user["id"])
    except members.MemberError as error:
        flash(str(error))
    else:
        flash("Request sent.")

    return redirect(url_for("pages.club", club_id=club_id))


@pages.route("/my-club/members/<int:user_id>/accept", methods=["POST"])
@auth.role_required("admin")
def accept_club_member(user_id):
    try:
        members.accept(get_db(), g.user["club_id"], user_id)
    except members.MemberError as error:
        flash(str(error))
    else:
        flash("Membership accepted.")

    return redirect(url_for("pages.my_club"))


# ---------------------------------------------------------------- events and seats (S10 to S14)

@pages.route("/events")
def events_page():
    upcoming = events.upcoming(get_db(), today())
    opened = None
    if request.args.get("e", "").isdigit():
        opened = events.get(get_db(), int(request.args["e"]), today())
        if opened is not None and not visible(opened):
            opened = None
    standing = my_standing(opened) if opened else None
    return render_template("events.html", upcoming=upcoming, clubs=all_clubs(), opened=opened,
                           standing=standing,
                           ticket_code=_panel_ticket(get_db(), opened["id"], standing) if opened else None)


@pages.route("/events/<int:event_id>/panel")
def event_panel(event_id):
    """The inside of the event drawer, as a piece of HTML."""
    event = get_event(event_id)
    if not visible(event):
        abort(404)
    standing = my_standing(event)
    return render_template("_panel.html", e=event, standing=standing,
                           ticket_code=_panel_ticket(get_db(), event_id, standing))


def seat_action(event_id, action):
    """Run reserve or cancel for the logged-in student and answer the page."""
    db = get_db()
    try:
        message = action(db, event_id)
        ok = True
    except seats.SeatError as error:
        message, ok = str(error), False
    event = get_event(event_id)
    if request.headers.get("X-Requested-With") == "fetch":
        standing = my_standing(event)
        return jsonify(
            ok=ok, messages=[message] + take_notices(),
            panel=render_template("_panel.html", e=event, standing=standing,
                                  ticket_code=_panel_ticket(db, event_id, standing)),
            card=render_template("_card.html", e=event),
        )
    flash(message)
    return redirect(url_for("pages.events_page", e=event_id))


@pages.route("/events/<int:event_id>/reserve", methods=["POST"])
@auth.role_required("student")
def reserve(event_id):
    def action(db, event_id):
        place = seats.reserve(db, event_id, g.user["id"], today())
        if place["state"] == "going":
            return "You have a seat."
        return f"The event is full. You are #{place['position']} on the waiting list."
    return seat_action(event_id, action)


@pages.route("/events/<int:event_id>/cancel", methods=["POST"])
@auth.role_required("student")
def cancel(event_id):
    def action(db, event_id):
        was = seats.standing(db, event_id, g.user["id"])["state"]
        promoted = seats.cancel(db, event_id, g.user["id"], today())
        if was == "waiting":
            return "You left the waiting list."
        if promoted is None:
            return "Seat cancelled."
        name = db.execute("SELECT name FROM users WHERE id = ?", (promoted,)).fetchone()["name"]
        return f"Seat cancelled. {name} was first on the waiting list and got it."
    return seat_action(event_id, action)


@pages.route("/my-events")
@auth.role_required("student")
def my_events():
    mine = events.mine(get_db(), g.user["id"], today())
    going = sum(1 for e in mine if e["standing"]["state"] == "going")
    return render_template("my_events.html", mine=mine, going=going, days=ui.week(today()))


# ---------------------------------------------------------------- log in (S1)

@pages.route("/login", methods=["GET", "POST"])
def login():
    failed = False
    if request.method == "POST":
        found = auth.check_login(get_db(), request.form.get("email"), request.form.get("password"))
        if found is not None:
            session.clear()
            session["user_id"] = found["id"]
            return redirect(auth.safe_next(request.args.get("next")) or url_for("pages.home"))
        failed = True
    need = request.args.get("need")
    return render_template("login.html", failed=failed, email=request.form.get("email", ""),
                           need=auth.ROLE_NAMES.get(need)), (401 if failed else 200)


@pages.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("pages.login"))


# ---------------------------------------------------------------- club admin (S5, S9, S15)

@pages.route("/events/new", methods=["GET", "POST"])
@auth.role_required("admin")
def new_event():
    form, errors = {"start": "12:00", "end": "14:00", "capacity": "40", "room": ROOMS[0]}, {}
    if request.method == "POST":
        form = request.form.to_dict()
        event_id, errors = events.create(get_db(), g.user["club_id"], form, today())
        if event_id is not None:
            flash(f"{form['title'].strip()} is saved as Pending. "
                  "Students will see it once Student Affairs approves it.")
            return redirect(url_for("pages.my_club"))
    return render_template("new_event.html", club=get_club(g.user["club_id"]), form=form, errors=errors,
                           rooms=ROOMS, categories=CATEGORIES), (400 if errors else 200)


@pages.route("/my-club/profile", methods=["GET", "POST"])
@auth.role_required("admin")
def club_profile():
    db = get_db()
    club_id = g.user["club_id"]
    club = db.execute("SELECT * FROM clubs WHERE id = ?", (club_id,)).fetchone()
    if club is None:
        abort(404)

    tagline, blurb = club["tagline"], club["blurb"]
    if request.method == "POST":
        tagline = request.form.get("tagline", "")
        blurb = request.form.get("blurb", "")
        try:
            club_rules.update_profile(db, club_id, club_id, tagline=tagline, blurb=blurb)
        except club_rules.ProfileError as error:
            flash(str(error))
        else:
            flash("Club profile saved.")
            return redirect(url_for("pages.my_club"))

    return render_template("club_profile.html", club=club, tagline=tagline, blurb=blurb)


@pages.route("/my-club")
@auth.role_required("admin")
def my_club():
    db = get_db()
    rows = events.for_club(db, g.user["club_id"], today())
    open_events = [e for e in rows if e["status"] == "approved" and not e["past"]]
    return render_template("my_club.html", club=get_club(g.user["club_id"]), rows=rows,
                           who={e["id"]: events.attendees(db, e["id"]) for e in open_events}, open_events=open_events,
                           membership_requests=members.requests(get_db(), g.user["club_id"]),
                           club_members=members.members(get_db(), g.user["club_id"]))


@pages.route("/my-club/check-in/<int:event_id>", methods=["GET", "POST"])
@auth.role_required("admin")
def club_checkin(event_id):
    event = get_event(event_id)
    if event is None:
        abort(404)
    if event["club_id"] != g.user["club_id"]:
        abort(403)
    if event["status"] != "approved":
        abort(404)

    db = get_db()
    if request.method == "POST":
        try:
            student = checkin.check_in(
                db, event_id, request.form.get("code", ""), current_app.config["SECRET_KEY"]
            )
        except checkin.CheckInError as error:
            flash(str(error))
        else:
            flash(f"{student} checked in.")
        return redirect(url_for("pages.club_checkin", event_id=event_id))

    return render_template("checkin.html", event=event, attendees=checkin.attendees(db, event_id))


def _panel_ticket(db, event_id, standing):
    if g.user and g.user["role"] == "student" and standing and standing["state"] == "going":
        return checkin.student_ticket(db, event_id, g.user["id"], current_app.config["SECRET_KEY"])
    return None


# ---------------------------------------------------------------- Student Affairs (S6, S7, S8)

@pages.route("/approvals")
@auth.role_required("officer")
def approvals():
    db = get_db()
    waiting = events.pending(db, today())
    rejecting = next((e for e in waiting if str(e["id"]) == request.args.get("reject")), None)
    return render_template(
        "approvals.html", waiting=waiting, rejecting=rejecting,
        clashes={e["id"]: events.clashes(db, e, today()) for e in waiting},
        counts={status: events.count_by(db, status) for status in ("pending", "approved", "rejected")},
    )


@pages.route("/approvals/<int:event_id>/approve", methods=["POST"])
@auth.role_required("officer")
def approve(event_id):
    event = get_event(event_id)
    try:
        events.approve(get_db(), event_id)
        flash(f"{event['title']} is approved and now on the {event['club_name']} page.")
    except events.ReviewError as error:
        flash(str(error))
    return redirect(url_for("pages.approvals"))


@pages.route("/approvals/<int:event_id>/reject", methods=["POST"])
@auth.role_required("officer")
def reject(event_id):
    get_event(event_id)
    try:
        events.reject(get_db(), event_id, request.form.get("reason"))
    except events.ReviewError as error:
        flash(str(error))
        return redirect(url_for("pages.approvals", reject=event_id))
    flash("Rejected. The club admin sees your reason.")
    return redirect(url_for("pages.approvals"))


# ---------------------------------------------------------------- credits, errors

@pages.route("/credits")
def credits():
    return render_template("credits.html", photos=ui.photo_credits())


@pages.app_errorhandler(404)
def not_found(_error):
    return render_template("error.html", code=404, text="This page does not exist."), 404


@pages.app_errorhandler(403)
def forbidden(_error):
    return render_template("error.html", code=403, text="Your account cannot do this."), 403


# ---------------------------------------------------------------- demo tools (test data only)
# Switched on by LAMMA_DEMO=1 (the default on a laptop). They exist so a demo can show the
# key rule live: switch test account in one click, let "another student" cancel, reset the week.

def demo_only():
    if not current_app.config["DEMO_TOOLS"]:
        abort(404)


@pages.route("/demo/login-as", methods=["POST"])
def demo_login_as():
    demo_only()
    found = get_db().execute("SELECT id FROM users WHERE email = ?", (request.form.get("email"),)).fetchone()
    if found is None:
        abort(404)
    session.clear()
    session["user_id"] = found["id"]
    return redirect(auth.safe_next(request.form.get("back")) or url_for("pages.home"))


@pages.route("/demo/reset", methods=["POST"])
def demo_reset():
    demo_only()
    get_db().close()
    g.pop("db", None)
    current_app.fill_database()
    session.clear()
    flash("The test week was loaded again.")
    return redirect(url_for("pages.home"))


@pages.route("/events/<int:event_id>/demo-cancel", methods=["POST"])
@auth.role_required("student")
def demo_cancel(event_id):
    """Another (test) student cancels their seat, so the promotion can be watched."""
    demo_only()

    def action(db, event_id):
        other = db.execute(
            "SELECT u.id, u.name FROM places p JOIN users u ON u.id = p.user_id "
            "WHERE p.event_id = ? AND p.kind = 'seat' AND u.name LIKE 'Test student%' ORDER BY p.id LIMIT 1",
            (event_id,),
        ).fetchone()
        if other is None:
            raise seats.SeatError("No test student holds a seat here.")
        promoted = seats.cancel(db, event_id, other["id"], today())
        if promoted is None:
            return f"{other['name']} cancelled their seat."
        name = db.execute("SELECT name FROM users WHERE id = ?", (promoted,)).fetchone()["name"]
        return f"{other['name']} cancelled. {name} was first on the waiting list and got the seat."
    return seat_action(event_id, action)
