# Definition of Done

> Proposed by the Product Owner. The team confirms or changes it at Sprint Planning; this file is then updated.

A story is **Done** when all of these are true:

1. **It does what its acceptance criteria say.** Every Given-When-Then on the Jira story passes when someone other than the author tries it in the browser.
2. **The rule is tested.** New rules have unit tests in `tests/`; a story that changes behaviour a user sees has a Gherkin scenario in `features/`.
3. **Everything is green.** `python -m ruff check .`, `python -m pytest` and `python -m behave` pass on the author's machine and in GitHub Actions.
4. **It was reviewed.** The change arrived in a pull request, and one other team member approved it. Nobody merges their own pull request without a review.
5. **It runs from the README.** A clean clone, the README's commands, and the page works with the seeded test data.
6. **Only test data.** No real student record, phone number or payment was added.
7. **Jira is honest.** The story is moved to Done only after the pull request is merged.

A story that fails any line goes back to In Progress, and the Product Owner does not accept it at the Sprint Review.
