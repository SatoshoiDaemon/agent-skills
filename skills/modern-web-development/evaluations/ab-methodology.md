# A/B evaluation methodology

## Question and control

Estimate whether this skill changes agent outcomes on browser-engineering tasks. For every task, compare the same agent/model/version and task prompt in two arms:

- Control: the agent has the same repository and normal tools but this skill is unavailable.
- Treatment: the identical environment plus modern-web-development.

The task prompt should describe the user's outcome and existing constraints without naming the API being evaluated unless the user request itself does so. Keep tool permissions, test access, network access, starting commit, dependency cache, and agent configuration identical. The skill is the only intended variable.

## Execution protocol

1. Freeze the task card, starter commit, browser matrix, grader, agent/model versions, and dates before runs.
2. Reset to a clean identical checkout for each trial. Randomize arm order and run order; isolate agent filesystem state and do not reveal prior trial output.
3. Run at least five independent trials per arm per scenario for exploratory comparison; use more when outcomes are variable. Treat five as a minimum for a pilot, not statistical proof. Report n, exclusions, uncertainty, and any infrastructure failures.
4. Have graders evaluate output without knowing the arm where practical. Use browser-observable assertions and human review for correctness/accessibility/security questions that automation cannot settle.
5. Record uncached input/output tokens, total tokens, wall-clock time excluding and including grading, tool calls, dependency changes, and test reliability.
6. Publish per-scenario results as well as aggregates. Do not pool unrelated tasks in a way that hides regressions.

## Score dimensions

Score each dimension on a documented 0–4 rubric: 0 = absent or harmful; 1 = major failure; 2 = partially meets; 3 = meets; 4 = exceeds the stated contract without material cost. Use pass/fail for hard safety invariants and keep the raw observations.

- Functional correctness and user-visible behavior.
- Compatibility and fallback correctness.
- Accessibility: semantics, keyboard, focus, screen-reader-relevant states, zoom, preferences.
- Performance evidence and observed regression risk.
- Complexity and maintainability.
- Dependencies introduced, package size, licensing, and runtime cost.
- Regressions against the starting application.
- Token usage and elapsed execution time.

Performance and accessibility scores require evidence beyond code intent. A task that does not expose a metric or user setting should be marked not applicable rather than guessed.

## Reporting template

For each case include commit, agent/model/version, browser versions, n per arm, exclusions, rubric results, failed assertions, manual review, dependency diff, token/time distributions, and confidence/limitations. Separate lab results from field data. Do not claim production Core Web Vitals improvement from a local Playwright run.

No A/B runs have been performed for this skill in this implementation. The published upstream dashboard evaluates Modern Web Guidance, not this artifact; its scores must not be attributed here.

