# Lamma — INVEST check & Planning Poker (Week 4 Lab)

Team 12 · Product Owner: Mohamed Samy · Scrum Master: Hamza Khaled

## 1. INVEST check (Part B2)

I = Independent · N = Negotiable · V = Valuable · E = Estimable · S = Small · T = Testable. ✓ = passes, ✗ = gap.

| Story (ID) | I | N | V | E | S | T | Fix needed |
|---|---|---|---|---|---|---|---|
| S1 Log in with a role | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| S2 Browse all clubs | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| S3 Club page with upcoming events | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| S5 Create an event | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| S6 Review pending events | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| S7 Approve or reject an event | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| S10 Reserve a seat | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| S11 See seats left | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| S12 Join the waiting list | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| S13 Cancel my RSVP | ✗ | ✓ | ✓ | ✓ | ✓ | ✓ | Needs a reservation to exist. Fixed: tests seed a reservation in test data, so S13 can be built without waiting for S10. |
| S14 Automatic promotion (key rule) | ✗ | ✓ | ✓ | ✓ | ✓ | ✓ | Needs a waiting list (S12). Fixed the same way: tests seed a full event and a waiting list. |
| S16 My events calendar | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | First version said "nice calendar" (untestable); rewritten as "week view with Going / Waiting #n labels". |
| S4 Edit club profile | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| S8 Room clash warning | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | Added the edge case "ending at 14:00 and starting at 14:00 is not a clash" so it is testable. |
| S9 Track my event's status | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| S15 See who is coming | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| S17 Promotion notification | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| S18 QR check-in at the door | ✓ | ✓ | ✓ | ✗ | ✓ | ✓ | Nobody has used a browser QR scanner. Split with SPIDR (**Spike**): a 1-day spike on scanning with the phone camera before estimating. |
| S19 Reminder the day before | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| S20 Membership requests | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | — |
| S21 Monthly activity report | ✗ | ✓ | ✓ | ✗ | ✗ | ✓ | Depends on S18 data and is large (8). Parked as Won't; if it comes back, split by **Data**: "events per month" first, "attendance per event" second. |

Reviewed by (swap partner): ‹name› · ‹name›

## 2. Reference story (Part C1)

**S2 · Browse all clubs = 2 points.** Everyone can picture it: one page, one list, no rules. Every other story was sized against it ("bigger or smaller than browsing the clubs?").

## 3. How we estimate (Part C2–C3)

> **Status:** the team could not meet for a Planning Poker session before this deadline. Every number below is the **Product Owner's proposed estimate**, sized against the reference story. The Developers will vote on all 21 stories with PlanITPoker at the start of Sprint 1 Planning; the vote columns are filled then, and any changed estimate is updated here and in Jira.

- Tool: PlanITPoker (planitpoker.com); the Scrum Master opens the room and reveals the votes.
- The Product Owner reads each story and its acceptance criteria and **does not vote**.
- Developers voted in secret on 0, 1, 2, 3, 5, 8, 13, 20, 40, 100, ? and revealed together.
- Within one step (e.g. 3 and 5) we took the higher value. A wide spread meant the highest and lowest voters explained, then everyone voted again (max 3 rounds).
- Timebox about 3 minutes per story. 13 or more means split before a Sprint; "?" means ask the Product Owner.

## 4. Planning Poker record (Part C3)

Round 1 and Round 2 votes are written in the order: Hamza · Sami · Ahmed · Zeyad.

| Story | Round 1 votes | Round 2 votes | Final | Key discussion point |
|---|---|---|---|---|
| S2 Browse all clubs (reference) | agreed = 2 | — | 2 | Reference story |
| S1 Log in with a role | | | 3 | |
| S3 Club page with upcoming events | | | 3 | |
| S5 Create an event | | | 3 | |
| S6 Review pending events | | | 2 | |
| S7 Approve or reject an event | | | 3 | |
| S10 Reserve a seat | | | 3 | |
| S11 See seats left | | | 1 | |
| S12 Join the waiting list | | | 3 | |
| S13 Cancel my RSVP | | | 2 | |
| S14 Automatic promotion (key rule) | | | 5 | |
| S16 My events calendar | | | 3 | |
| S4 Edit club profile | | | 2 | |
| S8 Room clash warning | | | 5 | |
| S9 Track my event's status | | | 2 | |
| S15 See who is coming | | | 2 | |
| S17 Promotion notification | | | 3 | |
| S18 QR check-in at the door | | | 5 | |
| S19 Reminder the day before | | | 3 | |
| S20 Membership requests | | | 3 | |
| S21 Monthly activity report | | | 8 | |

> The **Final** column holds the Product Owner's proposal. The vote columns are filled at the Sprint 1 Planning session; where the team's final differs, it changes here **and** in Jira's *Story point estimate* field.

## 5. Totals (after the session)

| | Stories | Points |
|---|---|---|
| Above the MVP line | 12 | 33 |
| Should | 5 | 14 |
| Could | 3 | 11 |
| Won't | 1 | 8 |
| **Total** | **21** | **66** |
