# Lamma kit (milestone 3)

This is the look and motion of Lamma, cloned from Phive Clubs (https://phive.pt/en), as plain files the team copies into the app. It uses no build step and no framework, so it works with server-made pages (Flask or Django templates) or with a front-end framework.

Open `index.html` through the study server (`http://localhost:5241/kit/index.html`) to see every component in every state. Each grey label has a **Beside Phive** button that opens the matching Phive section from the local study copy. The page source is the markup to copy.

Every number comes from `../ref/phive/SPEC.md`; the section is named in a comment above each block of `css/kit.css`.

## Files

| File | What it is |
|---|---|
| `css/tokens.css` | colours, the 16-column grid, Phive's type scale as `clamp()`, the free fonts |
| `css/kit.css` | every component; class names start with `lm-` |
| `js/lamma-motion.js` | smooth scroll, the curtain, the bar, the menu, the drawers, and every `data-lm` entrance |
| `js/dials.js` | the two drawer dials as SVG strings |
| `lib/` | GSAP 3.12.5, ScrollTrigger 3.12.5, SplitText 3.13.0, Lenis 1.1.5: local copies, GreenSock standard licence (no charge) |
| `fonts/` | Archivo, Oswald, Inter Tight (SIL OFL) and Permanent Marker (Apache 2.0) |

## Using it on a page

```html
<link rel="stylesheet" href="kit/css/tokens.css">
<link rel="stylesheet" href="kit/css/kit.css">
<script src="kit/lib/gsap.min.js"></script>
<script src="kit/lib/ScrollTrigger.min.js"></script>
<script src="kit/lib/SplitText.min.js"></script>
<script src="kit/lib/lenis.min.js"></script>
<body class="lm">
  <div class="lm-curtain" aria-hidden="true"><div class="top"></div><div class="bottom"></div><div class="line"><div class="inner"></div></div></div>
  … page …
  <nav class="lm-bar-dock">…</nav>
  <script type="module">import { init } from "./kit/js/lamma-motion.js"; init();</script>
</body>
```

`init()` starts smooth scrolling and plays the curtain. Then it starts the bar and every element that has a `data-lm` value: `split`, `rolling`, `hero`, `cards`, `days`, `table`, `choices`, `filter`, `team`, `chead`, `bold` or `fade`. Clicking an internal link closes the curtain before the browser moves to the next page. To skip that on a link, give it `data-no-curtain`.

## Which story uses which component

| Story | Screen | Components |
|---|---|---|
| S1 Log in | Log in | `lm-form`, `lm-choices` (role cards), `lm-fields`, `lm-form-error` |
| S2 Browse clubs | Clubs | `lm-pagehead`, club panels (preview `clubs.html`) |
| S3 Club page | Club | `lm-chead`, `lm-details`, `lm-stats`, `lm-rolling`, `lm-cards`, `lm-days` + `lm-table` |
| S5 Create event | New event | `lm-form`, room `lm-choice`s, `lm-field.is-error` + `lm-field-msg`, `sent()` |
| S6, S7, S8 Approvals | Approvals | `lm-table.is-wide`, `lm-actions`, `lm-row.is-clash` + `lm-warn`, reject `lm-drawer` |
| S10–S14 Reserve, seats, waiting list, cancel, promotion | Event drawer | `lm-card` (`data-seats`), `lm-drawer`, `seatsDial`, `timeDial`, `lm-toast` |
| S16 My events | My events | `lm-pagehead`, `lm-choices` (counts), `lm-days`, `lm-table` with `lm-badge--going` / `--wait` |

## Rules the kit keeps

- **The page only shows what the server says.** The drawer's button, seats left and waiting positions come from the server; no seat logic lives in this JavaScript.
- **Accessibility:**
  - Drawers are `role="dialog"`; Escape and the scrim close them, and focus returns to the opener.
  - The menu is a real button with `aria-expanded`.
  - Filters and tabs use `aria-pressed`; room cards use `radio` / `aria-checked`.
  - Errors use `aria-invalid` with a message linked by `aria-describedby`.
- **Reduced motion:** with `prefers-reduced-motion`, smooth scroll, scrubs, loops, the curtain and the card tilt are off, and entrances become short fades.
- **Photos:** `lm-ph` is a placeholder in Phive's own style. Put a real `<img>` inside it and the placeholder hides itself. No AI images, and no stock photos posing as ECU.

## Differences from Phive, on purpose

- The drawer's seat button sits under the title, so it is always on screen during the demo. Phive's drawer has no button.
- Phive's Rive files (dials, sticker art, burger, loader art) and its three.js scenes are not used. The dials are our own SVGs. The loader is the curtain alone.
- The timetable scrolls sideways natively, with mouse drag added on desktop. Phive uses GSAP Draggable with inertia.
- On the officer's table the last column holds Approve and Reject.

## Checked

| Width | What was checked |
|---|---|
| 1440 | curtain, hero ribbon, cards and their entrance, day tabs, timetable, drawer opening (all five states and the reject drawer), Escape closing it, the menu with its scrim, the form |
| 390 | the page has no sideways scroll; the timetable drags (646 px of content in a 359 px window); the waiting-list drawer; the form |

Not checked yet:

- the reduced-motion path in a real browser setting;
- the curtain across a real page change (the gallery only has links inside the page);
- tablet widths (744–1023);
- the font choice, which is still open: Archivo or Oswald, buttons at the top left.
