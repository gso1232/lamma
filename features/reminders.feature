Feature: Reminder the day before
  Scenario Outline: Who gets a reminder
    Given an approved event "Arduino Workshop" with 2 seats
    And the event is in <days> days
    And the seats are taken by "Sara"
    When "Sara" opens Lamma
    Then "Sara" has <reminders> reminders

    Examples:
      | days | reminders |
      | 1    | 1         |
      | 2    | 0         |
      | 0    | 0         |

  Scenario: A student on the waiting list receives no reminder
    Given an approved event "Arduino Workshop" with 1 seats
    And the event is tomorrow
    And the seats are taken by "Sara"
    And the waiting list is "Omar"
    When "Omar" opens Lamma
    Then "Omar" has 0 reminders

  Scenario: Opening Lamma again does not queue another reminder
    Given an approved event "Arduino Workshop" with 2 seats
    And the event is tomorrow
    And the seats are taken by "Sara"
    When "Sara" opens Lamma
    Then "Sara" has 1 reminders
    When "Sara" opens Lamma
    Then the visit queues 0 new reminders
    And "Sara" has 1 reminders
