# Screen: My events

- **Story:** S16 My events calendar · SCRUM-22 · Sprint 3. Later S19, a reminder the day before (SCRUM-29).
- **Looks like:** Phive's timetable page (SPEC §4.5). It is in the kit gallery's "lm-days · lm-table" block.
- **Suggested route:** `GET /me/events`

## Kit pieces

1. `lm-pagehead` with `t1` "My events" and a script line "your week, <first name>".
2. `lm-choices` with three summary cards:
   - Going (count);
   - Waiting (count);
   - Find more (a link to Events).
3. `lm-days`: "All week" first, then one tab per day with its date.
4. `lm-table`:

   | Column | Content |
   |---|---|
   | (icon) | |
   | Event | title and club |
   | When | day, start — end |
   | Duration | |
   | Room | |
   | Status | a badge, see below |

## Status badge

| Status | Badge |
|---|---|
| Going | `lm-badge--going` "Going" |
| Waiting | `lm-badge--wait` "Waiting #n" |

Estimation.md fixed the wording: "week view with Going / Waiting #n labels".

## Data from the server

The student's held seats and waiting places for the shown week, earliest first, with their positions.

## States

| State | What shows |
|---|---|
| Events this week | one row each |
| A day with none | "Nothing on this day" (`lm-empty`) |
| Promoted from the waiting list | the badge turns to Going on the next load |
| Today's row | `lm-now` marks it with a 4 px accent bar |

## Boxes

- Desktop: rows 83 tall, table 12 of 16 columns.
- Phone: rows 48 tall, and everything after the name drags sideways.
- Day tabs: 37 tall, with a 35.5 px radius.

## Motion

- `days`: tabs rise from the centre.
- `table`: rises 60 px over 2 s.
- `choices`: cards rise in turn.
