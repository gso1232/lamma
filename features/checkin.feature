Feature: Check-in at the door
  Background:
    Given an approved event "Arduino Workshop" with 2 seats
    And the seats are taken by "Sara"
    And the waiting list is "Omar"

  Scenario: A seat holder is checked in
    When the admin checks in the ticket of "Sara"
    Then "Sara" is marked as attended

  Scenario: A waiting student has no valid ticket
    When the admin checks in the ticket of "Omar"
    Then the check-in is refused with "Not valid for this event"

  Scenario: A ticket works only once
    Given the admin checked in the ticket of "Sara"
    When the admin checks in the ticket of "Sara"
    Then the check-in is refused with "Already checked in"
