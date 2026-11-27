# Screen: Event cards and the event drawer

**Stories (all SCRUM, Sprints 2–3):**

| Story | Jira | Sprint |
|---|---|---|
| S10 Reserve a seat | SCRUM-17 | 2 |
| S11 Seats left | SCRUM-18 | 2 |
| S12 Waiting list | SCRUM-19 | 2 |
| S13 Cancel | SCRUM-20 | 3 |
| S14 Automatic promotion (the key rule) | SCRUM-21 | 3 |

Later: S17 Promotion notification (SCRUM-27).

**Looks like:** Phive's class card and class drawer (SPEC §4.3, §4.4). See the kit gallery's "Event drawer" block: every state below opens there.

**Suggested routes:**

- `GET /events/<id>`: the drawer as its own page, so it can be linked; it opens over the list.
- `POST /events/<id>/reserve`
- `POST /events/<id>/cancel`

## Kit pieces

**Card** (`lm-card`):

- `data-seats="free|last|full"`;
- `lm-date` (day and month);
- the time and room;
- `lm-card-seats` (label, plus a bar whose width = seats taken ÷ capacity);
- `lm-card-row` (icon, title, category tag).

**Drawer** (`lm-drawer`):

1. Close button.
2. `lm-drawer-title`.
3. `lm-drawer-meta`: club, day and date, time, room, category.
4. `lm-drawer-act`: the one action for this student, see below.
5. `lm-drawer-body`: `timeDial(minutes)`, the photo, `seatsDial(taken, capacity)`.
6. `lm-drawer-desc`.

## The action block, by state: the server decides, the page only shows it

| State | Shown | Exact text |
|---|---|---|
| Seats free | dark big pill + note | "Reserve a seat" · "N seats left. One seat per student." |
| Last seat | dark big pill + note | "Reserve the last seat" · "Only 1 seat left." |
| Full, not on the list | dark big pill + note | "Join the waiting list" · "This event is full. N people are waiting. If someone cancels, the first person in line gets the seat automatically." |
| Waiting | `lm-drawer-pos` "#2" + `l1` + note + outline pill | "on the waiting list" · "You move up by yourself when a seat frees. If you get one, it shows here and in My events." · "Leave the waiting list" |
| Going | `lm-toast` + note + outline pill | "✓ You have a seat" · "It is in My events. Can't come? Cancel so the next person gets it." · "Cancel my seat" |
| Past event | no action | "This event has ended" (only approved future events accept RSVPs) |

## What the key rule means for this screen (from `docs/week4/stories.md`)

- **At most one place per event per student.** Show one action, never "reserve" and "join" together.
- **Free seats never go below zero.** The page reloads its state from the server after every action. It never subtracts on its own.
- **Promotion is automatic.** A promoted student sees "Going" the next time the page loads. S17 adds a notification later.

## Boxes (Phive at 1440)

- Card: 325.7 × 500.5.
- Drawer: 75% wide (100% on a phone). Title 264 px, shrunk by the kit to fit at most two lines.
- Media: 392 × 578.
- Dials: 77 px.

## Motion

- Cards stretch in, then tilt on hover.
- The drawer opens over 1 s (expo.out) and closes with Escape or the scrim. Focus goes to the close button, and back to the card on close.
