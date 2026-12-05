# AI log

How AI was used to build Lamma, so the examiners and the team can see which work came from it.
The tool was **Claude** (an AI coding assistant by Anthropic). The README says the same under "AI assistance".
Commits written with it carry a `Co-Authored-By: Claude` line in the commit message, so `git log` shows them.

## What it was used for

| When | What | How the AI was used |
|---|---|---|
| 2026-11-27 | Project set-up, database schema, test data, UI kit | Wrote the code and the layout from the team's backlog and screens. |
| 2026-11-27 | Key rule: seats, waiting list, automatic promotion (S10, S12-S14) | Wrote the unit tests first, then the code in `seats.py`; the Gherkin scenarios in `features/waiting_list.feature`. |
| 2026-11-27 | Event rules and pages (S1-S16), CI, Dockerfile, README, docs | Wrote the code, the tests and the documents. |
| 2026-12-02 | Stories S4, S18, S19, S20 | Helped write each member's code and tests; each member committed and opened their own pull request. |
| 2026-12-02 | Study sheets and demo-day sheets | Wrote the explanations of each story's code that the members study. |
| 2026-12-04 | Deployment on Vercel with a Postgres database | Wrote the database adapter and the deployment set-up. |
| 2026-12-06 | Fix: the event drawer did not scroll with the mouse wheel | Found the cause (the smooth-scroll library) and fixed it. |
| 2026-12-06 | Feedback record, Sprint 4 retro, this log | Wrote down what the team reported. |

## Rules we kept

- No secret (database password, API key) was given to the AI or written into the repository; the database address lives only in Vercel's settings.
- Only test data is used in the app: no real names, student IDs or phone numbers.
- User feedback, the retrospective and the role rotation are what the team really did; the AI only wrote them down.

## What each member checks before the evaluation

Each member must be able to explain the code and the test of their own story without help.
The study sheets in the team's handout explain each story's code line by line.

## Members' own notes

Add here any other AI use (for example asking a chatbot to explain code or Gherkin), one line each: date, member, what for.

| Date | Member | What for |
|---|---|---|
| | | |
