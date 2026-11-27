# Lamma — User Stories (Week 4 Lab)

**Team 12 · Lamma · Section 1 · Idea #5 Student Clubs & Events Hub**
Product Owner: Mohamed Samy · Scrum Master: Hamza Khaled · Developers: Sami Mohamed, Ahmed Abdelhaleem, Zeyad Ali
Jira: `mohamed204430.atlassian.net` · space **Lamma - Team 12** (key `SCRUM`)

## Product vision

For students, club organisers and the Student Affairs office at ECU, who today announce and register for events through scattered WhatsApp groups, Instagram pages and Google Forms, **Lamma** is one website where every club lists its events, students reserve a seat in one click, and Student Affairs approves each event before it goes public. Unlike a Google Form, Lamma knows how many seats an event has: when it is full, new students join a waiting list, and when someone cancels, the first person on the list gets the seat automatically.

## Users

| User | What they need from Lamma |
|---|---|
| **Student** | Find events, reserve a seat, know whether they got in |
| **Club admin** | Publish events and know who is coming |
| **Student Affairs officer** | Approve events and keep two events out of the same room at the same time |

## Epics (story-map backbone)

| Epic | Jira | Goal |
|---|---|---|
| E0 Accounts and roles | SCRUM-5 | Every user signs in with a test account and only sees the actions of their role. |
| E1 Club pages | SCRUM-6 | Students can find every club and its upcoming events in one place. |
| E2 Event creation and approval | SCRUM-7 | Clubs publish events only after Student Affairs approves them, so rooms never clash. |
| E3 RSVP, seats and waiting list | SCRUM-8 | Students reserve a limited seat or join a fair waiting list that promotes people automatically. |
| E4 My events | SCRUM-9 | Each student sees the events they are going to or waiting for. |

## Key rule (unit-tested and described in Gherkin)

> When an event is full, new RSVPs join the waiting list; a cancellation promotes the first person on it.

Decisions the Product Owner made so the rule can be tested:
- A student holds **at most one place per event**: a seat *or* a waiting-list position, never both, never two.
- Free seats can **never drop below zero**, even when two students reserve the last seat at the same moment.
- The waiting list is **first come, first served**. Promotion is automatic; the promoted student does not have to confirm.
- A student who leaves the waiting list loses their position; everyone behind moves up by one.
- Only **approved** events accept RSVPs. Events in the past accept no RSVPs or cancellations.

---

## Top 6 stories with acceptance criteria (copied from Jira)

### 1 · SCRUM-11 · S1 Log in with a role · E0 · MVP · 3 pts

```gherkin
Story: As a user, I want to log in with a test account that has a role
       (student, club admin or officer), so that I only see the actions
       that belong to my role.

Scenario: Club admin logs in
  Given the seeded test account "admin.robotics@test.lamma"
  When they log in with the correct password
  Then they see "Create event"
  And they do not see "Approve events"

Scenario: Wrong password
  Given I am on the login page
  When I enter a registered test e-mail and a wrong password
  Then I see "Email or password is incorrect"
  And I am still logged out
```

### 2 · SCRUM-12 · S2 Browse all clubs · E1 · MVP · 2 pts

```gherkin
Story: As a student, I want to see a list of all clubs,
       so that I know which clubs exist.

Scenario: Clubs are listed
  Given 6 clubs exist
  When I open "Clubs"
  Then I see 6 cards, each with the club's name and short description

Scenario: No clubs yet
  Given no clubs exist
  When I open "Clubs"
  Then I see "No clubs yet"
```

### 3 · SCRUM-13 · S3 Club page with upcoming events · E1 · MVP · 3 pts

```gherkin
Story: As a student, I want to open a club's page with its description and
       upcoming approved events, so that I can decide what to attend.

Scenario: Only approved upcoming events are shown
  Given the Robotics club has 2 approved future events and 1 pending event
  When I open the Robotics club page
  Then I see the 2 approved events, earliest first
  And I do not see the pending event

Scenario: An event that has ended
  Given an approved Robotics event ended yesterday
  When I open the Robotics club page
  Then that event is not listed under "Upcoming"
```

### 4 · SCRUM-14 · S5 Create an event · E2 · MVP · 3 pts

```gherkin
Story: As a club admin, I want to create an event with a title, date and time,
       room and seat capacity, so that it can be sent for approval.

Scenario: Valid event is sent for approval
  Given I am logged in as the Robotics club admin
  When I create "Arduino Workshop" on 3 December, 12:00-14:00, Hall A, 40 seats
  Then the event is saved with status "Pending"
  And students cannot see it yet

Scenario: Capacity of zero
  Given I am creating an event
  When I enter 0 seats and submit
  Then I see "Capacity must be at least 1" next to the seats field
  And nothing is saved
```

### 5 · SCRUM-15 · S6 Review pending events · E2 · MVP · 2 pts

```gherkin
Story: As a Student Affairs officer, I want to see all pending events in one list,
       so that I can review them in one place.

Scenario: Only pending events, oldest request first
  Given 3 pending events and 2 approved events
  When I open "Pending approvals"
  Then I see exactly the 3 pending events
  And the oldest request is at the top

Scenario: Nothing to review
  Given there are no pending events
  When I open "Pending approvals"
  Then I see "Nothing is waiting for approval"
```

### 6 · SCRUM-16 · S7 Approve or reject an event · E2 · MVP · 3 pts

```gherkin
Story: As a Student Affairs officer, I want to approve or reject an event,
       with a reason when I reject, so that only approved events are published.

Scenario: Approve an event
  Given "Arduino Workshop" is pending
  When I approve it
  Then its status becomes "Approved"
  And it appears on the Robotics club page

Scenario: Reject without a reason
  Given "Arduino Workshop" is pending
  When I press "Reject" without writing a reason
  Then I see "A reason is required"
  And the status stays "Pending"
```

---

## The rest of the backlog (Product Owner's order)

Acceptance criteria for these stories are in each Jira story's description.

| # | Jira | ID | Story | Epic | Priority | Pts |
|---|---|---|---|---|---|---|
| 7 | SCRUM-17 | S10 | As a student, I want to reserve a seat at an approved event that has free seats, so that I know I have a place. | E3 | MVP · Must | 3 |
| 8 | SCRUM-18 | S11 | As a student, I want to see how many seats are left, so that I know whether to hurry. | E3 | MVP · Must | 1 |
| 9 | SCRUM-19 | S12 | As a student, I want to join the waiting list when an event is full and see my position, so that I can still get in. | E3 | MVP · Must | 3 |
| 10 | SCRUM-20 | S13 | As a student, I want to cancel my seat or leave the waiting list, so that someone else can take my place. | E3 | MVP · Must | 2 |
| 11 | SCRUM-21 | S14 | **Key rule.** As a student on the waiting list, I want to be moved into a seat automatically when one frees up, so that I don't have to keep checking. | E3 | MVP · Must | 5 |
| 12 | SCRUM-22 | S16 | As a student, I want a "My events" calendar of the events where I hold a seat or am waiting, so that I don't forget them. | E4 | MVP · Must | 3 |
| 13 | SCRUM-23 | S4 | As a club admin, I want to edit my club's description and logo, so that students see up-to-date information. | E1 | Should | 2 |
| 14 | SCRUM-24 | S8 | As an officer, I want to be warned when an event uses a room that is already booked at an overlapping time, so that two events don't clash. | E2 | Should | 5 |
| 15 | SCRUM-25 | S9 | As a club admin, I want to see whether my event is pending, approved or rejected, with the reason, so that I know what to do next. | E2 | Should | 2 |
| 16 | SCRUM-26 | S15 | As a club admin, I want to see the attendee list and the waiting list of my event, so that I can plan the room and materials. | E3 | Should | 2 |
| 17 | SCRUM-27 | S17 | As a student, I want a notification when I am promoted from the waiting list, so that I know I have a seat. | E3 | Should | 3 |
| 18 | SCRUM-28 | S18 | As a club admin, I want to check students in by scanning the QR code on their ticket, so that we know who actually attended. | E3 | Could | 5 |
| 19 | SCRUM-29 | S19 | As a student, I want a reminder the day before my event, so that I don't forget. | E4 | Could | 3 |
| 20 | SCRUM-30 | S20 | As a student, I want to request membership of a club, so that the club knows I am interested. | E1 | Could | 3 |
| 21 | SCRUM-31 | S21 | As an officer, I want a monthly report of events and attendance, so that I don't build the university's activity report by hand. | E2 | Won't (this release) | 8 |

### Key-rule scenarios (S14, SCRUM-21)

```gherkin
Scenario: A seat frees up and the first person waiting gets it
  Given "Arduino Workshop" is full
  And Sara is first and Omar is second on the waiting list
  When a seat holder cancels
  Then Sara holds a seat
  And Omar is first on the waiting list
  And the event is still full

Scenario: Nobody is waiting
  Given "Arduino Workshop" is full and nobody is waiting
  When a seat holder cancels
  Then the event shows "1 seat left"

Scenario: Two students take the last seat at the same moment
  Given "Arduino Workshop" has 1 seat left
  When Sara and Omar reserve at the same moment
  Then exactly one of them holds a seat
  And the other is first on the waiting list
```

## Totals

| | Stories | Points |
|---|---|---|
| Above the MVP line (label `MVP` in Jira) | 12 | **33** |
| Should | 5 | 14 |
| Could | 3 | 11 |
| Won't (this release) | 1 | 8 |
| **Backlog total** | **21** | **66** |

Story IDs (S1…S21) are stable names; the order of the backlog is the order of this file and of the Jira backlog.
