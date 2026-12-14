# Test-driven development

TDD is a feedback loop for specifying behavior and shaping design. It is not a command to create tests before understanding the problem, nor a promise that test-first work guarantees correctness.

## Red-Green-Refactor

1. Clarify the desired behavior, constraints, boundary conditions and contract. For a legacy system, separate desired behavior from the behavior currently observed.
2. Write one focused test whose oracle follows from the requirement, invariant or acceptance criterion.
3. Run it and inspect the failure. Red must be caused by the missing behavior. A syntax error, missing dependency, bad fixture, wrong path or unrelated environment failure is not useful Red evidence.
4. Implement the smallest correct change that satisfies the behavior.
5. Run the new test, then the relevant existing tests. Capture exact outcomes.
6. Refactor while preserving behavior, then rerun the checks.
7. Inspect remaining risks: boundary cases, failure behavior, integration semantics, authorization, coverage and (for high-risk logic) mutation evidence.

Do not write a test that merely encodes an existing implementation. If the implementation already exists, derive the oracle independently from its contract and look for a discriminating case.

## Styles

- **Outside-in TDD:** start with an externally visible acceptance or API scenario, then add narrower tests and design seams as needed. Useful when user workflow or contract is unclear; can be slow if every loop starts a full environment.
- **Inside-out TDD:** begin with a well-understood domain rule or value object, then compose outward. Useful for pure logic; risks optimizing a unit that does not satisfy the actual flow.
- **ATDD:** collaborators agree on examples and acceptance criteria before implementation. Examples clarify the user's guarantee but still need negative, failure and operational cases.
- **BDD:** use shared vocabulary and executable scenarios when stakeholders benefit. Gherkin syntax itself does not guarantee behavior quality; avoid duplicating all examples across every layer.
- **Regression-driven development:** reproduce a real defect with the narrowest test that fails for the intended reason, fix it, and keep the test.

## Characterization tests

Use characterization tests when changing legacy behavior that lacks reliable documentation. Record stable, externally observable current behavior before refactoring, especially edge cases and integration effects. Label it as observed behavior, not automatically as desired behavior. Confirm with an owner or requirement before locking a questionable result into a permanent contract. Remove or revise characterizations when a deliberate product behavior change is approved.

## Common failure modes

- A Red test fails because its mock was never configured or test infrastructure is broken.
- The test copies the production algorithm and shares the same defect.
- The agent changes the expectation until the implementation passes without checking the requirement.
- The first test exercises only the happy path while the rule has several partitions or states.
- The implementation grows to satisfy a test that was based on a false assumption.
- Refactoring changes behavior because only the new test was rerun.

When Red is inconclusive, repair the environment or choose a simpler observable scenario. When no deterministic test can model a failure, use a controlled test harness or state the validation limitation explicitly.
