"""Logging in with a test account, roles, and the form-token check (S1)."""

import secrets
from functools import wraps

from flask import abort, current_app, g, redirect, request, session, url_for
from werkzeug.security import check_password_hash

from .db import get_db

ROLE_NAMES = {"student": "students", "admin": "club admins", "officer": "Student Affairs"}


def check_login(db, email, password):
    """Return the user's row when the e-mail and password match, else None."""
    user = db.execute("SELECT * FROM users WHERE email = ?", ((email or "").strip().lower(),)).fetchone()
    if user is None or not check_password_hash(user["password_hash"], password or ""):
        return None
    return user


def load_user():
    """Before every request: find who is logged in (or nobody)."""
    user_id = session.get("user_id")
    g.user = get_db().execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone() if user_id else None


def role_required(role):
    """Only let users with this role open the page; everyone else is sent to Log in."""
    def decorator(view):
        @wraps(view)
        def wrapped(**kwargs):
            if g.user is None or g.user["role"] != role:
                if request.method == "POST":
                    abort(403)
                return redirect(url_for("pages.login", next=request.full_path.rstrip("?"), need=role))
            return view(**kwargs)
        return wrapped
    return decorator


def menu_items(user):
    """The menu shows only the actions of the user's role."""
    items = [("Home", "pages.home"), ("Clubs", "pages.clubs"), ("Events", "pages.events_page")]
    if user is not None:
        if user["role"] == "student":
            items.append(("My events", "pages.my_events"))
        if user["role"] == "admin":
            items += [("New event", "pages.new_event"), ("My club's events", "pages.my_club")]
        if user["role"] == "officer":
            items.append(("Approvals", "pages.approvals"))
    return items


def safe_next(target):
    """Only follow a "next" address that stays on this site."""
    return target if target and target.startswith("/") and not target.startswith("//") else None


# ---------- form token: a POST must carry the token this session was given ----------

def csrf_token():
    if "csrf" not in session:
        session["csrf"] = secrets.token_urlsafe(16)
    return session["csrf"]


def check_csrf():
    if request.method != "POST" or not current_app.config["CSRF"]:
        return
    sent = request.form.get("csrf") or request.headers.get("X-CSRF-Token") or ""
    if not secrets.compare_digest(sent, session.get("csrf", "")) or not sent:
        abort(400, "The form expired. Go back, reload the page and try again.")
