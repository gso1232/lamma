"""Test data. Every club, student and event here is invented: no real student records.

Dates are counted from "today", so the seeded week always looks current.
Every test account has the same password, TEST_PASSWORD.
"""

import sqlite3
from datetime import date, timedelta
from functools import lru_cache

from werkzeug.security import generate_password_hash

from .db import create_tables, transaction

TEST_PASSWORD = "lamma123"

ROOMS = ["Hall A", "Hall B", "Lab 3", "Theatre", "Room 214", "Room 108", "Studio 2", "Courtyard"]
CATEGORIES = ["Workshop", "Talk", "Competition", "Social"]

CLUBS = [
    # id, name, short, tagline, kind, room, colour, blurb
    ("robotics", "Robotics Club", "Robotics", "Things that move", "Engineering", "Lab 3", 1,
     "We build things that move: Arduino, sensors and small robots, one workshop at a time."),
    ("debate", "Debate Society", "Debate", "Say it out loud", "Public speaking", "Room 214", 2,
     "Weekly motions, mock tournaments and a lot of polite disagreement."),
    ("photo", "Photography Club", "Photo", "Look twice", "Arts", "Studio 2", 3,
     "Photo walks, lighting sessions and an end-of-term exhibition."),
    ("music", "Music Club", "Music", "Turn it up", "Arts", "Theatre", 4,
     "Open mics, jam sessions and the spring concert."),
    ("chess", "Chess Club", "Chess", "Your move", "Games", "Room 108", 5,
     "Casual boards every week and a blitz tournament every month."),
    ("volunteer", "Volunteering Club", "Volunteer", "Show up for others", "Community", "Hall B", 6,
     "Food-bank days, campus clean-ups and charity drives."),
]

NAMED_STUDENTS = ["Sara", "Omar", "Laila", "Youssef"]
FILLER_STUDENTS = 63  # "Test student 01" .. "Test student 63" fill seats so the counts look like a real week

# slug, club, title, category, status, day offset, start, end, room, capacity,
# seats (named students, number of fillers, first filler), waiting list, description
EVENTS = [
    ("arduino", "robotics", "Arduino Workshop", "Workshop", "approved", 3, "12:00", "14:00", "Hall A", 40,
     (["Sara"], 27, 1), [],
     "Wire your first circuit, blink an LED, then read a sensor. Kits are provided; bring a laptop "
     "with the Arduino IDE installed."),
    ("race", "robotics", "Line-Follower Race", "Competition", "approved", 6, "13:00", "16:00", "Lab 3", 24,
     ([], 24, 30), ["Omar", "Sara", "Laila"],
     "Teams of two race the robots they built this term on a taped track. Fastest clean lap wins."),
    ("motion", "debate", "Open-Book Exams?", "Talk", "approved", 1, "14:00", "15:30", "Room 214", 60,
     ([], 41, 1), [],
     "This house would make every exam open-book. Two teams, one motion, and the audience votes at the end."),
    ("nightwalk", "photo", "Night Photo Walk", "Social", "approved", 2, "17:00", "19:00", "Courtyard", 15,
     ([], 14, 1), [],
     "A slow walk around campus after sunset. Long exposures, street lights, and tips on holding the "
     "camera still."),
    ("openmic", "music", "Open Mic", "Social", "approved", 3, "15:00", "17:00", "Theatre", 120,
     (["Sara"], 62, 1), [],
     "Five minutes on stage for anyone who signs up at the door. Sound check from 14:30."),
    ("blitz", "chess", "Blitz Tournament", "Competition", "approved", 0, "13:00", "15:00", "Room 108", 32,
     ([], 32, 1), ["Youssef"],
     "Five-minute games, Swiss system, six rounds. Clocks and boards provided."),
    ("foodbank", "volunteer", "Food Bank Day", "Social", "approved", 5, "10:00", "13:00", "Hall B", 50,
     ([], 22, 1), [],
     "Packing food boxes for local families. Gloves and water provided; wear closed shoes."),
    ("lighting", "photo", "Portrait Lighting 101", "Workshop", "approved", 0, "16:00", "17:30", "Studio 2", 20,
     (["Sara"], 8, 1), [],
     "One lamp, one reflector, one face. How light direction changes a portrait."),
    ("oldtalk", "debate", "Freshers' Debate", "Talk", "approved", -6, "14:00", "15:00", "Room 214", 60,
     ([], 50, 1), [],
     "Last week's opening debate."),
    ("drones", "robotics", "Drone Basics", "Workshop", "pending", 8, "12:00", "14:00", "Hall A", 40,
     ([], 0, 1), [],
     "Indoor flying with small practice drones."),
    ("acoustic", "music", "Acoustic Night", "Social", "pending", 10, "15:00", "17:00", "Theatre", 120,
     ([], 0, 1), [],
     "Unplugged sets from club members."),
    ("mun", "debate", "Mock Model UN", "Competition", "pending", 8, "13:00", "15:00", "Hall A", 80,
     ([], 0, 1), [],
     "Two committees, one crisis."),
]
# when each pending event was requested: days before today, time
REQUESTED = {"drones": (6, "10:12"), "acoustic": (5, "16:40"), "mun": (4, "09:05")}


@lru_cache(maxsize=1)
def _password_hash():
    """Hashing is slow on purpose; every test account shares one password, so hash it once."""
    return generate_password_hash(TEST_PASSWORD)


def filler_name(number):
    return f"Test student {number:02d}"


def seeded_for(db):
    """The day the test week in this database was loaded for, or None."""
    try:
        row = db.execute("SELECT value FROM meta WHERE key = 'seeded_for'").fetchone()
    except sqlite3.OperationalError:      # an older database without the meta table
        return None
    return row["value"] if row else None


def seed(db, today):
    """Empty the database and fill it with the test week, counted from `today` ("YYYY-MM-DD")."""
    day0 = date.fromisoformat(today)
    create_tables(db)
    with transaction(db):
        db.execute("INSERT INTO meta (key, value) VALUES ('seeded_for', ?)", (today,))
        db.executemany(
            "INSERT INTO clubs (id, name, short, tagline, kind, room, color, blurb, photo) VALUES (?,?,?,?,?,?,?,?,?)",
            [(*club, f"club-{club[0]}.jpg") for club in CLUBS],
        )

        def add_user(email, name, role, club_id=None):
            cur = db.execute(
                "INSERT INTO users (email, name, role, club_id, password_hash) VALUES (?,?,?,?,?)",
                (email, name, role, club_id, _password_hash()),
            )
            return cur.lastrowid

        user_id = {}
        for name in NAMED_STUDENTS:
            user_id[name] = add_user(f"{name.lower()}.student@test.lamma", name, "student")
        for number in range(1, FILLER_STUDENTS + 1):
            user_id[filler_name(number)] = add_user(f"student{number:02d}@test.lamma", filler_name(number), "student")
        for club in CLUBS:
            add_user(f"admin.{club[0]}@test.lamma", f"{club[2]} admin", "admin", club[0])
        add_user("officer@test.lamma", "Student Affairs", "officer")

        for slug, club, title, category, status, offset, start, end, room, capacity, seats, waiting, text in EVENTS:
            days_ago, at = REQUESTED.get(slug, (10, "09:00"))
            cur = db.execute(
                "INSERT INTO events (club_id, title, category, status, requested_at, date, start, end, room, "
                "capacity, description, photo) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
                (club, title, category, status, f"{day0 - timedelta(days=days_ago)} {at}",
                 str(day0 + timedelta(days=offset)), start, end, room, capacity, text, f"event-{slug}.jpg"),
            )
            named, fillers, first = seats
            holders = named + [filler_name(n) for n in range(first, first + fillers)]
            db.executemany("INSERT INTO places (event_id, user_id, kind) VALUES (?,?,'seat')",
                           [(cur.lastrowid, user_id[name]) for name in holders])
            db.executemany("INSERT INTO places (event_id, user_id, kind) VALUES (?,?,'waiting')",
                           [(cur.lastrowid, user_id[name]) for name in waiting])
