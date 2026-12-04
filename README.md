# Lamma

**Every club. Every seat. One place.**

Lamma is a website where every university club lists its events, students reserve a seat in one click, and Student Affairs approves each event before it goes public. Unlike a Google Form, Lamma knows how many seats an event has: when it is full, new students join a waiting list, and when someone cancels, the first person on the list gets the seat automatically.

Team 12 · SET 312 Agile Software Engineering · Idea #5 *Student Clubs & Events Hub* · Dr Cherry Aly

> **Test data only.** Every club, student and event in this project is invented. No real student records, phone numbers or payments.

## Run it

You need Python 3.10 or newer.

```bash
git clone <this repository>
cd lamma
python -m venv .venv
.venv\Scripts\activate            # macOS / Linux: source .venv/bin/activate
python -m pip install -r requirements.txt
python run.py
```

Open <http://localhost:5000>. The first start creates `instance/lamma.sqlite` and fills it with a test week counted from today.

With Docker instead:

```bash
docker build -t lamma .
docker run -p 8000:8000 lamma     # then open http://localhost:8000
```

### Live demo

<https://lamma-clubs.vercel.app> (Vercel, test data only). Same code, one difference: a web host keeps no
files, so there the app is given a Postgres database (Neon, free tier) through `DATABASE_URL` instead of
`instance/lamma.sqlite`. `src/lamma/pg.py` makes that connection behave like the SQLite one, so the rules in
`seats.py` and the other files did not change. To publish a new version: `vercel deploy --prod` in this folder.

### Test accounts

Every test account has the password `lamma123`.

| Account | Role |
|---|---|
| `sara.student@test.lamma` | Student. Has three seats and is #2 on the Line-Follower Race waiting list |
| `omar.student@test.lamma` | Student. #1 on that waiting list |
| `admin.robotics@test.lamma` | Club admin (also `admin.debate`, `admin.photo`, `admin.music`, `admin.chess`, `admin.volunteer`) |
| `officer@test.lamma` | Student Affairs officer |

The **Demo · test data** panel (top right) switches account in one click and reloads the test week. It is on by default; start with `LAMMA_DEMO=0` to hide it.

The test week always starts today: in demo mode the app loads it again on the first start of each new day, so the events never look finished. To load it again by hand, use **Reset all test data** in the Demo panel, or delete `instance/lamma.sqlite` and start the app.

## Test it

```bash
python -m ruff check .                                   # linter
python -m pytest                                         # 98 unit and page tests
python -m pytest --cov=lamma --cov-report=term-missing   # with coverage (94%)
python -m behave                                         # 33 Gherkin scenarios, 146 steps
```

GitHub Actions runs all four on every pull request (`.github/workflows/ci.yml`).

## The key rule

> When an event is full, new RSVPs join the waiting list; a cancellation promotes the first person on it.

It lives in one file, [`src/lamma/seats.py`](src/lamma/seats.py), and nowhere else. The pages only show what it returns.

| Decision | How the code keeps it |
|---|---|
| One place per student per event (a seat **or** a waiting position) | `UNIQUE (event_id, user_id)` on the `places` table, and a check in `reserve()` |
| Free seats never drop below zero, even when two students reserve at the same moment | every write runs in one `BEGIN IMMEDIATE` transaction (`db.transaction`) |
| First come, first served; promotion is automatic | the waiting list is ordered by row id; `cancel()` promotes the smallest id |
| Only approved events that have not passed can change | `_open_event()` refuses everything else |

It was written test-first: `tests/test_seats.py` (15 tests, including two threads racing for the last seat) and `features/waiting_list.feature`.

## What is where

```
run.py                      start the app on this computer
wsgi.py  build_public.py    how the web host starts the app and serves its static files
src/lamma/
  __init__.py               create_app(): settings, first-start test data
  db.py  schema.sql         the SQLite connection, transactions, the seven tables
  pg.py                     the same connection on Postgres, used only by the live demo
  seats.py                  THE KEY RULE: reserve, cancel, automatic promotion     (S10, S12, S13, S14)
  events.py                 create / approve / reject, room clash, page queries    (S3, S5-S9, S15, S16)
  auth.py                   log in, roles, the form token                          (S1)
  views.py                  one function per page; no rules in here
  ui.py                     dates, labels, the two SVG dials
  seed.py                   the test week
  templates/                Jinja pages built from the UI kit
  static/kit/               the shared UI kit (CSS, motion, fonts)
  static/photos/            illustrative photos and credits.json
tests/                      pytest: test_seats, test_events, test_pages
features/                   Gherkin .feature files and their steps (behave)
.github/workflows/ci.yml    the CI pipeline
docs/project/               vision, definition of done, implementation handout
docs/week4/                 story map, backlog, estimation, forecast
docs/ui/                    one page per screen
```

## Stories

| Story | Status |
|---|---|
| S1 Log in with a role | done |
| S2 Browse all clubs · S3 Club page with upcoming events | done |
| S5 Create an event · S6 Review pending events · S7 Approve or reject | done |
| S10 Reserve a seat · S11 Seats left · S12 Waiting list · S13 Cancel · **S14 Automatic promotion** | done |
| S16 My events | done |
| S8 Room clash warning · S9 Event status for the admin · S15 Who is coming · S17 Promotion notice | done |
| S4 Edit club profile (Zeyad) · S18 Check-in at the door (Hamza) · S19 Reminder (Ahmed) · S20 Membership requests (Sami) | done |
| S21 Monthly report | not started (stretch) |

## Team

| Member | Role in Sprints 0–2 | Role from Sprint 3 |
|---|---|---|
| Mohamed Samy | Product Owner, developer | Developer |
| Hamza Khaled | Scrum Master, developer | Developer |
| Sami Mohamed | Developer | Scrum Master, developer |
| Ahmed Abdelhaleem | Developer | Product Owner, developer |
| Zeyad Ali | Developer | Developer |

The Product Owner and Scrum Master roles rotate at Sprint 3, as the course brief asks.

## Credits

- **Look and motion.** They follow Phive Clubs (phive.pt, by Bürocratik), studied for this course project. None of Phive's code, images or fonts are used.
- **AI assistance.** The UI kit and a large part of the application code were written with an AI assistant (Claude), directed and reviewed by the team. The commit history marks those commits with a `Co-Authored-By` line.
- **Photos.** Illustrations from Wikimedia Commons under free licences; authors and licences are listed on the site's *Photo credits* page and in `src/lamma/static/photos/credits.json`. They do not show ECU clubs, students or events.
- **Fonts.** Archivo, Oswald and Inter Tight (SIL Open Font Licence), Permanent Marker (Apache 2.0). **Animation.** GSAP and Lenis.
