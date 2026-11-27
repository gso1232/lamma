# Lamma — Baseline velocity & forecast (Week 4 Lab, Part D)

Team 12 · Our Sprints are **one week** long (course brief: Sprint 1–4 = Weeks 8–11), so the commitment test used a one-week Sprint.

## 1. Commitment test (baseline velocity)

Starting from the top of the backlog, stories are pulled into an imaginary one-week Sprint until the Developers say "this is all we can finish". The cut below is the Product Owner's proposal; the Developers confirm or move it in the session, and the numbers in section 3 follow from wherever they stop.

| Order | Story | Pts | Running total |
|---|---|---|---|
| 1 | S1 Log in with a role | 3 | 3 |
| 2 | S2 Browse all clubs | 2 | 5 |
| 3 | S3 Club page with upcoming events | 3 | 8 |
| 4 | S5 Create an event | 3 | 11 |
| — | *stop: "this is all we can finish"* | | **11** |

**Baseline velocity ≈ 11 points per one-week Sprint.**

## 2. Cross-check with capacity

| | |
|---|---|
| People | 5 (the PO and SM also develop) |
| Available per person per Sprint | about 1.25 person-days (other courses, labs, exams) |
| Raw capacity | 5 × 1.25 = 6.25 person-days |
| Focus factor | × 0.8 = **5 person-days per Sprint** |
| 11 points in 5 person-days | about 0.45 person-days per point |

The four stories above (log-in, two club pages, event form) look like five person-days of work, so the capacity check does not contradict 11.

## 3. Forecast

| Your team | Value |
|---|---|
| Total backlog points | **66** |
| Baseline velocity (points per Sprint) | **11** |
| Sprints needed (rounded up) | 66 ÷ 11 = 6 → **6 Sprints** |
| Sprints available this semester | **4** (Sprints 1–4, Weeks 8–11) |
| Points above the MVP line | **33** (12 stories, label `MVP` in Jira) |

The whole backlog does not fit: 4 Sprints × 11 = 44 points. The Product Owner drew the MVP line at **33 points**, which fits in three Sprints and leaves Sprint 4 (≈ 11 points) for feedback fixes and the first Should stories (S8 room clash, S9 event status). The Could and Won't stories wait for a later release.

| Sprint | Week | Planned | Cumulative |
|---|---|---|---|
| 1 · Walking skeleton | 8 | 8 (lower: repo, CI and first deploy) | 8 |
| 2 · Deliver | 9 | 12 | 20 |
| 3 · MVP & feedback | 10 | 13 | **33 → MVP line reached** |
| 4 · Improve | 11 | ≈ 11 | ≈ 44 |

After Sprint 1 the Scrum Master replaces the baseline with the **measured** velocity and redraws this table.

## 4. Reflection on the estimation

The hardest story to size was S14, the automatic promotion from the waiting list: it looks like one button, but two students taking the last seat at the same moment makes it the most uncertain story, so it got 5 instead of 3. S18 (QR check-in) could not be estimated honestly because nobody on the team has used a browser QR scanner, so it needs a one-day spike first, and S21 (monthly report) was parked because it depends on S18's data. Comparing every story with one reference ("browse all clubs" = 2) was much easier than guessing hours. These estimates are still the Product Owner's alone; the team votes on them in Sprint 1 Planning, and the forecast will change once we measure our real velocity.
