Feature: Seats and the waiting list
  As a student
  I want a seat when there is one, and a fair place in line when there is not
  So that I never have to keep checking whether I got in

  # The key rule of Lamma (stories S10, S12, S13, S14):
  # when an event is full, new RSVPs join the waiting list;
  # a cancellation promotes the first person on it.

  Background:
    Given an approved event "Arduino Workshop" with 2 seats

  Scenario: Reserve a free seat
    When "Sara" reserves a seat
    Then "Sara" holds a seat
    And the event has 1 seat left

  Scenario: A student cannot hold two places on one event
    Given the seats are taken by "Sara"
    When "Sara" reserves a seat
    Then the request is refused with "You already have a place on this event."
    And the event has 1 seat left

  Scenario: A full event puts the student on the waiting list
    Given the seats are taken by "Mona" and "Karim"
    And the waiting list is "Omar"
    When "Sara" reserves a seat
    Then "Sara" is number 2 on the waiting list
    And the event has 0 seats left

  Scenario: A seat frees up and the first person waiting gets it
    Given the seats are taken by "Mona" and "Karim"
    And the waiting list is "Sara" then "Omar"
    When "Mona" cancels
    Then "Sara" holds a seat
    And "Omar" is number 1 on the waiting list
    And the event has 0 seats left
    And "Sara" is told "A seat freed up: you now have a seat at Arduino Workshop."

  Scenario: Nobody is waiting, so the seat becomes free
    Given the seats are taken by "Mona" and "Karim"
    When "Mona" cancels
    Then the event has 1 seat left
    And "Mona" has no place on the event

  Scenario: Leaving the waiting list moves everyone behind up
    Given the seats are taken by "Mona" and "Karim"
    And the waiting list is "Omar" then "Sara" then "Laila"
    When "Sara" cancels
    Then "Laila" is number 2 on the waiting list
    And the event has 0 seats left

  Scenario Outline: Seats left after a cancellation
    Given the seats are taken by "Mona" and "Karim"
    And <waiting> students are on the waiting list
    When "Mona" cancels
    Then the event has <left> seats left
    And <still_waiting> students are still waiting

    Examples:
      | waiting | left | still_waiting |
      | 0       | 1    | 0             |
      | 1       | 0    | 0             |
      | 3       | 0    | 2             |

  Scenario: An event that is not approved yet takes no reservations
    Given a pending event "Drone Basics" with 40 seats
    When "Sara" reserves a seat
    Then the request is refused with "This event is not open for reservations."
