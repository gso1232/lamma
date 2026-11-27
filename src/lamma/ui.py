"""Small helpers the templates use: dates, labels, the two dials and photo lookups."""

import json
import math
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

from markupsafe import Markup

PHOTOS = Path(__file__).with_name("static") / "photos"
WHITE_TEXT_CLUBS = {4, 6}      # club colours dark enough to need white initials


def day_name(day):
    """ "2026-12-03" -> "Thursday" """
    return date.fromisoformat(day).strftime("%A")


def short_date(day):
    """ "2026-12-03" -> "3 Dec" """
    d = date.fromisoformat(day)
    return f"{d.day} {d.strftime('%b')}"


def week(today):
    """The seven days starting today, as "YYYY-MM-DD" strings."""
    start = date.fromisoformat(today)
    return [str(start + timedelta(days=n)) for n in range(7)]


def initials(text):
    return "".join(word[0] for word in text.split())[:2].upper()


def seat_label(event):
    """The one line that says how full an event is (S11)."""
    if event["left"] == 0:
        return f"Full · {event['waiting']} waiting" if event["waiting"] else "Full"
    return "1 seat left" if event["left"] == 1 else f"{event['left']} seats left"


def seat_state(event):
    return "full" if event["left"] == 0 else "last" if event["left"] == 1 else "free"


def percent_taken(event):
    return round(event["taken"] / event["capacity"] * 100)


@lru_cache(maxsize=1)
def _photo_files():
    return {p.name for p in PHOTOS.glob("*.jpg")}


def has_photo(name):
    """True when the photo file exists; a page with no photo falls back to the kit's placeholder."""
    return bool(name) and name in _photo_files()


@lru_cache(maxsize=1)
def photo_credits():
    path = PHOTOS / "credits.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []


# ---------- the two drawer dials, drawn as SVG (the same drawings as kit/js/dials.js) ----------

def seats_dial(taken, capacity):
    """A ring that fills with the share of seats taken, with 12 ticks around it."""
    radius = 30
    around = 2 * math.pi * radius
    share = min(1, taken / capacity) if capacity > 0 else 0
    ticks = ""
    for i in range(12):
        angle = i / 12 * 2 * math.pi
        s, c = math.sin(angle), math.cos(angle)
        ticks += (f'<line x1="{38.5 + s * 34:.2f}" y1="{38.5 - c * 34:.2f}" x2="{38.5 + s * 37:.2f}" '
                  f'y2="{38.5 - c * 37:.2f}" stroke="currentColor" stroke-width="1.2"/>')
    return Markup(
        f'<svg viewBox="0 0 77 77" role="img" aria-label="{taken} of {capacity} seats taken">{ticks}'
        f'<circle cx="38.5" cy="38.5" r="{radius}" fill="none" stroke="currentColor" stroke-opacity=".25" '
        'stroke-width="6"/>'
        f'<circle cx="38.5" cy="38.5" r="{radius}" fill="none" stroke="currentColor" stroke-width="6" '
        f'stroke-dasharray="{around * share:.1f} {around:.1f}" transform="rotate(-90 38.5 38.5)"/></svg>'
    )


def time_dial(minutes):
    """A stopwatch whose wedge shows the length of the event, out of 3 hours."""
    share = max(0, min(1, minutes / 180))
    angle = share * 2 * math.pi
    x, y = 38.5 + math.sin(angle) * 24, 42 - math.cos(angle) * 24
    if share >= 1:
        wedge = '<circle cx="38.5" cy="42" r="24" fill="currentColor"/>'
    else:
        large = 1 if share > .5 else 0
        wedge = f'<path d="M38.5 42 L38.5 18 A24 24 0 {large} 1 {x:.2f} {y:.2f} Z" fill="currentColor"/>'
    return Markup(
        f'<svg viewBox="0 0 77 77" role="img" aria-label="{minutes} minutes">'
        '<circle cx="38.5" cy="42" r="28" fill="none" stroke="currentColor" stroke-width="1.6"/>'
        '<rect x="33" y="4" width="11" height="6" fill="none" stroke="currentColor" stroke-width="1.6"/>'
        f'<line x1="38.5" y1="10" x2="38.5" y2="14" stroke="currentColor" stroke-width="1.6"/>{wedge}</svg>'
    )


def register(app):
    """Make the helpers available in every template."""
    app.jinja_env.globals.update(
        day_name=day_name, short_date=short_date, initials=initials, seat_label=seat_label, seat_state=seat_state,
        percent_taken=percent_taken, has_photo=has_photo, seats_dial=seats_dial, time_dial=time_dial,
        WHITE_TEXT_CLUBS=WHITE_TEXT_CLUBS,
    )
