Feature: Log in with a role
  As a user
  I want to log in with a test account that has a role
  So that I only see the actions that belong to my role

  # Story S1. Only seeded test accounts exist; no real student data is stored.

  Scenario: A club admin sees the club admin's actions
    When "admin.robotics@test.lamma" logs in with the password "lamma123"
    Then the menu shows "New event"
    And the menu does not show "Approvals"

  Scenario: A student sees the student's actions
    When "sara.student@test.lamma" logs in with the password "lamma123"
    Then the menu shows "My events"
    And the menu does not show "New event"

  Scenario: A wrong password is refused
    When "sara.student@test.lamma" logs in with the password "not-my-password"
    Then the page says "Email or password is incorrect"
    And nobody is logged in
