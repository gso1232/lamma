Feature: Edit the club profile
  Scenario: The admin changes the description
    When the Robotics admin sets the club description to "We race robots."
    Then the Robotics club description is "We race robots."

  Scenario: An empty description is refused
    When the Robotics admin sets the club description to ""
    Then the admin is told "A description is required"
