# Screen: Approvals

**Stories:** S6 Review pending events · SCRUM-15 · Sprint 2. S7 Approve or reject · SCRUM-16 · Sprint 2. S8 Room clash warning · SCRUM-24 (Should).
**Who sees it:** Student Affairs officers only.
**Looks like:** Phive has no such screen. It is drawn in Phive's timetable language (SPEC §4.5) and drawer (§4.4). See the kit gallery's "Approvals" and "Reject" blocks, and `preview/approvals.html`.
**Suggested routes:** `GET /approvals`, `POST /events/<id>/approve`, `POST /events/<id>/reject`

## Kit pieces

1. `lm-pagehead`: `t1` "Approvals" with the script line "oldest first".
2. `lm-choices`: counts for Pending · Approved · Rejected.
3. `lm-table.is-wide`, columns:

   | Column | Content |
   |---|---|
   | (icon) | the club's icon |
   | Event | title and club |
   | Requested | date and time |
   | When | date, start — end |
   | Room · seats | the room and the capacity |
   | (actions) | `lm-actions`: Approve (`lm-pill--fill`) and Reject (outline) |

4. Reject opens an `lm-drawer`:
   - title "Reject <event>?" and the meta line;
   - a wide textarea labelled "Reason (the club admin sees this)";
   - the buttons "Reject event" and "Keep it pending".

## States and exact text

| State | What shows |
|---|---|
| Three pending, two approved (S6 scenario 1) | exactly the 3 pending, **oldest request first** |
| None pending (scenario 2) | **"Nothing is waiting for approval"** (`lm-empty`) |
| Approve (S7 scenario 1) | the status becomes Approved, and the event appears on its club page |
| Reject with no reason (scenario 2) | **"A reason is required"** under the textarea (`is-error`); the status stays Pending |
| Room clash (S8) | `lm-row is-clash` (red left edge) plus `lm-warn`: "⚠ <room> is also requested <start>–<end> by <event>". An event ending at 14:00 and one starting at 14:00 do **not** clash. |

## Boxes

Rows are 83 tall (48 on a phone). The table is 14 of 16 columns wide on desktop. On a phone the columns after the name drag sideways, and the icon and name stay put.

## Motion

- `table` entrance.
- The drawer opens `xPercent 10→0` and fades in.
- After approving, the row can collapse (not in the kit yet). A full reload also works.
