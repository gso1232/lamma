Feature: Events are approved before students see them
  As a Student Affairs officer
  I want to approve or reject every event before it is published
  So that two events never use the same room at the same time

  # Stories S5 (create), S7 (approve or reject) and S8 (room clash).

  Scenario: A new event waits for approval
    When the Robotics admin creates "Sumo Robots" in "Lab 3" from "12:00" to "14:00" with 18 seats
    Then the event is saved as "pending"
    And students cannot see "Sumo Robots"

  Scenario: An event needs at least one seat
    When the Robotics admin creates "Sumo Robots" in "Lab 3" from "12:00" to "14:00" with 0 seats
    Then the form says "Capacity must be at least 1"
    And nothing is saved

  Scenario: An approved event is published
    Given a pending event "Drone Basics" with 40 seats
    When the officer approves it
    Then students can see "Drone Basics"

  Scenario: Rejecting needs a reason
    Given a pending event "Drone Basics" with 40 seats
    When the officer rejects it with the reason ""
    Then the officer is told "A reason is required"
    And the event is saved as "pending"

  Scenario: The club admin sees why an event was rejected
    Given a pending event "Drone Basics" with 40 seats
    When the officer rejects it with the reason "Room unavailable"
    Then the event is saved as "rejected"
    And its reason is "Room unavailable"

  Scenario Outline: The officer is warned about a room clash
    Given an approved event "Arduino Workshop" in "Hall A" from "12:00" to "14:00"
    And a pending event "Mock Model UN" in "<room>" from "<start>" to "<end>"
    Then the officer sees <clashes> clash for "Mock Model UN"

    Examples:
      | room   | start | end   | clashes |
      | Hall A | 13:00 | 15:00 | 1       |
      | Hall A | 14:00 | 16:00 | 0       |
      | Hall B | 12:00 | 14:00 | 0       |
