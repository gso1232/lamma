# Screen: Home

**Story:** none yet. No backlog story covers a home page. A home is useful for the demo, so it is up to the PO to add one (for example: "As a student, I want to see this week's events when I open Lamma, so that I don't miss one"), or to point `/` at the events list.

**Looks like:** Phive's home (SPEC §4.1, 4.2, 4.10, 4.11). The still is `preview/home.html`; the ribbon is the first block of the kit gallery.

## Kit pieces, top to bottom

1. `lm-hero` (`data-lm="hero"`): the photo, the photo card, the ribbon with "Lamma" in both halves, and the CTA "See this week's events".
2. An `s2` line and the `lm-stack` "Save your seat" with its script line.
3. The club photo grid "pick your club". This one is not in the kit: Phive's version is scroll-scrubbed and photo-heavy, so it waits for real photos.
4. `lm-stats` "How a seat works on Lamma", with four cells: reserve, waiting list, promotion, approval.
5. `lm-bold` "Together".
6. `lm-rolling` "Events", then `lm-filter` and `lm-cards` with the upcoming events.
7. The footer, with the team.

## Data from the server

The next approved events, with their seats left (for the ticker and the cards).
