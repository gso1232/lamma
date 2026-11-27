# Screen: Log in

**Story:** S1 Log in with a role · SCRUM-11 · Sprint 1
**Looks like:** Phive's "Schedule a visit" form page (SPEC §4.8). See it in the kit gallery's form block.
**Suggested route:** `GET/POST /login`

## Kit pieces

`lm-form` > `lm-form-head` (h1 `t4` "Log in" + `l1` "Test accounts only · no real student data") > `lm-form-block` with the role cards (`lm-choices`, three `lm-choice` buttons: Student, Club admin, Student Affairs) > `lm-form-block` with `lm-fields` (E-mail, Password) > `lm-send` with `lm-pill lm-pill--dark lm-pill--big` "Log in".

## Data from the server

The three seeded test accounts, for the role cards. A card only fills in the e-mail field; the password is always typed.

## States and exact text

| State | What shows |
|---|---|
| Empty | the cards and both fields empty |
| Wrong password (S1 scenario 2) | `lm-form-error` reading **"Email or password is incorrect"** above the fields; the user stays logged out; the e-mail is kept and the password is cleared |
| Logged in | redirect to Home; the bar's right button shows the user's initial; the menu shows only the role's items |

The scenario "Club admin logs in" says the admin sees "Create event" and does not see "Approve events". The menu and the pages must follow that, not only the buttons.

## Boxes (from Phive)

| Part | Desktop 1440 | Phone 390 |
|---|---|---|
| Title | 125.75 px at y 63 | 68 px |
| Role cards | 140 × 207, 36 px under the block line | 100 × 139.6, in a sideways row |
| Inputs | 776 wide, 48 tall, label 11 px above | full width minus 10 px each side |

## Motion

- `data-lm="split"` on the title.
- `data-lm="choices"` on the cards.
- The curtain plays on the way to Home.

## Accessibility

- The role cards are a `radiogroup`.
- The fields have real `<label>`s.
- The error has `role="alert"`, and the password field gets `aria-invalid="true"`.
