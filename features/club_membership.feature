Feature: Club membership
  Scenario: A student asks to join and the admin accepts
    When "Sara" asks to join the Robotics club
    And the Robotics admin accepts "Sara"
    Then "Sara" is a member of the Robotics club

  Scenario: Asking twice is refused
    Given "Sara" asked to join the Robotics club
    When "Sara" asks to join the Robotics club
    Then the request is refused with "You already asked to join this club."
