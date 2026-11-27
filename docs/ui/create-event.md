# Screen: New event

- **Story:** S5 Create an event · SCRUM-14 · Sprint 1. Later S9 (the event's status) adds a status list.
- **Looks like:** Phive's "Schedule a visit" form (SPEC §4.8). See the kit gallery's form block, which is this screen.
- **Who sees it:** club admins only.
- **Suggested route:** `GET/POST /events/new`

## Kit pieces

1. `lm-form-head`: `t4` "New event" and an `l1` line with the club and the admin's e-mail.
2. A `fieldset.lm-form-block` "Choose the room": the room cards (`lm-choice`, `role="radio"`).
3. A `lm-form-block` "Fill in the details", holding `lm-fields`:

   | Field | Type |
   |---|---|
   | Title | text, wide |
   | Date | `type="date"` |
   | Category | select: Workshop, Talk, Competition, Social |
   | Starts | `type="time"` |
   | Ends | `type="time"` |
   | Seats | number |
   | Room | read-only, filled from the card |
   | What happens | textarea, wide |

4. `lm-legal` "Sent to Student Affairs".
5. The send pill "Send for approval".

## States and exact text

| State | What shows |
|---|---|
| Valid (S5 scenario 1) | saved with status **Pending**; students cannot see it. Show the sent state with `sent(form, "Sent for approval")` from the kit, or redirect to the admin's status list. |
| Seats 0 (scenario 2) | `lm-field is-error` on Seats, with **"Capacity must be at least 1"** next to it; `lm-form-error` "Not sent · Fix the field marked in red."; nothing is saved |
| Server validation | the server decides. The page only shows what comes back, and keeps what the user typed. |

## Boxes

- Desktop: room cards 140 × 207; inputs 776 wide, halves 376 with a 24 px gap.
- Phone: cards 100 × 139.6 in a sideways row; one input per row.

## Motion

- `split` on the title.
- `choices` on the cards.
- The kit's `sent()` after a successful save.

## Accessibility

- Seats gets `aria-invalid="true"` and `aria-describedby` pointing at the message.
- The error block has `role="alert"`.
