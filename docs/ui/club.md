# Screen: Club page

**Stories:** S3 Club page with upcoming events · SCRUM-13 · Sprint 1. Later S4 (edit description and logo) and S15 (who is coming, for the club admin).
**Looks like:** Phive's club page `/en/clubs/lisbon` (SPEC §4.6, 4.7, 4.3, 4.5).
**Suggested route:** `GET /clubs/<slug>`

## Kit pieces, top to bottom

1. `lm-chead` (`data-lm="chead"`): the club photo, the name in `lm-chead-name`, a script line with its kind, an `lm-ticker` at the top, and the pill "See its events".
2. `lm-details`: a `t4` tagline, a `headline` description, and three `lm-details-info` columns: Where we meet · Next event · Club admin.
3. `lm-stats`: Meets in · Upcoming events · Seats reserved. **Every number is computed by the server.**
4. Events: an `s2` line, `lm-rolling` "Events", an `lm-filter` with the categories this club uses, and `lm-cards`.
5. This week: an `s2` line, `lm-rolling` "This week", `lm-days`, and `lm-table` with the columns Event · When · Duration · Room · Seats.
6. The footer, and the bar with `lm-anchors` (Overview · Events · This week).

## Data from the server

- The club.
- Its **approved** future events, earliest first.
- For each event: seats taken, capacity, and how many are waiting.

## States and exact text

| State | What shows |
|---|---|
| Two approved, one pending (S3 scenario 1) | only the 2 approved events, earliest first; the pending one never appears |
| An event ended yesterday (scenario 2) | it is not under "Upcoming" |
| No upcoming events | "No upcoming events" in place of the cards; the week table reads "Nothing on this day" |

Seat labels on the cards (`data-seats` sets the colour):

| Seats left | Label | `data-seats` |
|---|---|---|
| more than 1 | "N seats left" | `free` |
| 1 | "1 seat left" | `last` |
| 0 | "Full · N waiting" | `full` |

## Boxes (Phive at 1440)

- Header: 900 tall.
- Details: 1365 tall, with Phive's sticker art. Ours is shorter, because it has no art.
- Stats box: about 440–560 wide.
- Cards: 325.7 × 500.5, four in a row.
- Table rows: 83 tall, 12 of 16 columns wide.

On a phone: cards two in a row, table rows 48 tall, and the table drags sideways.

## Motion

| Element | Hook |
|---|---|
| Header photo | `chead` |
| Tagline | `split` |
| Rolling titles | scrubbed (`rolling`) |
| Cards | stretch in, then tilt on hover (`cards`) |
| Day tabs | rise from the centre (`days`) |
| Table | rises (`table`) |
| Anchors strip | shows scroll progress |
