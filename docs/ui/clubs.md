# Screen: Clubs

- **Story:** S2 Browse all clubs · SCRUM-12 · Sprint 1
- **Looks like:** Phive's clubs page (`clubs-showcase`, SPEC §4.12). See `preview/clubs.html` for the still.
- **Suggested route:** `GET /clubs`

## Kit pieces

`lm-pagehead` (`t1` "Clubs" + script "find your people") and one panel per club:

- a rounded `lm-ph` filling the panel;
- the club's short name in `t2` white;
- its kind in `t6` and its meeting room in an `lm-oval`;
- two pills: "Explore club" (`lm-pill--fill`) and the number of upcoming events (outline), both linking to the club page.

The panel markup is in `preview/js/render.js` (`P.clubs`); it uses the kit's classes.

## Data from the server

Every club: name, short name, kind, room, and the count of approved upcoming events.

## States and exact text

| State | What shows |
|---|---|
| Clubs exist (S2 scenario 1) | one card per club, each with its name and short description |
| No clubs (scenario 2) | **"No clubs yet"** (`lm-empty`) |
| A club with no events | the second pill reads "No events yet" |

## Boxes

- Desktop: panels `clamp(420px, 56vw, 820px)` tall with a 12 px radius, separated by the grid padding.
- Phone: the same, stacked.

## Motion

- Phive tips each panel away as it scrolls past: `yPercent −40`, `rotationX 25`, `z −200`, fading out, scrubbed. This is not in the kit yet. Add it in Sprint 4, or leave the panels still.
- Entrances: `data-lm="fade"` on each panel.
