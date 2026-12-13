# Implementation and regression workflows

## Develop a feature with TDD

**Activate when:** implementing behavior where a focused feedback loop can clarify contract and design.

**Inputs:** desired behavior, acceptance criteria, existing implementation, test commands, runtime and local conventions.

**Read:** [TDD](../test-driven-development.md), [unit testing](../unit-testing.md), [assertion quality](../assertion-quality.md).

**Procedure:** clarify the requirement; select a discriminating example; write the test with an independent oracle; run it and inspect that the failure is the missing behavior; implement the smallest correct change; run new and relevant existing tests; refactor; evaluate remaining boundary, integration and risk gaps.

**Decision criteria:** Red is caused by missing behavior, Green protects the contract, and refactoring does not change behavior.

**Risks:** configuration failures mistaken for Red, expectation changes that excuse a bug, copied implementation logic in the oracle, or only testing the happy path.

**Validation:** show exact command/output, relevant broader checks and any unavailable dependency.

**Complete when:** behavior is specified by meaningful tests, checks pass as observed, and residual risks are stated.

## Reproduce and fix a regression

**Activate when:** a reported defect, incident or escaped bug should become a durable regression test.

**Inputs:** sanitized reproduction, affected version, expected behavior, observed behavior, environment and impact.

**Read:** [test design](../test-design.md), [test-suite audit](../test-suite-audit.md), relevant boundary references.

**Procedure:** reproduce on a safe environment; minimize the trigger; identify a public boundary and violated invariant; add a test that fails for the defect before the fix; confirm failure cause; implement fix; run the regression and related suite; inspect persisted state and side effects.

**Decision criteria:** regression test is deterministic and distinguishes the defect from correct behavior. If production data is needed, generate a synthetic equivalent.

**Risks:** reproducer depends on timing, real secrets, live production state or an unrelated test issue; fix only masks symptom.

**Validation:** rerun the original minimal reproducer and verify no neighboring behavior regressed.

**Complete when:** the test reproduces the original defect, passes with the fix, and incident links/assumptions are documented.

## Modernize a legacy test suite

**Activate when:** brittle, slow, opaque or weak tests impede safe changes.

**Inputs:** current behaviors, flaky history, runtime, test inventory, failure data, ownership and constraints on behavior change.

**Read:** [test architecture](../test-architecture.md), [anti-patterns](../anti-patterns.md), [flaky tests](../test-data-flaky-tests.md), [testability](../testability.md).

**Procedure:** establish baseline and tests that detect known regressions; inventory tests by guarantee and dependency; preserve characterization of stable observed behavior; separate behavior from incidental implementation; repair the weakest high-risk oracle first; reduce shared state; migrate in small slices; rerun at each step.

**Decision criteria:** remove/merge a test only when its guarantee is redundant and no unique invariant, environment or boundary is lost.

**Risks:** replacing a useful characterization with an unverified desired behavior, broad rewrites masking coverage loss, changed test runtime.

**Validation:** compare baseline and post-change reports, run representative seeded failures/mutants, verify migration slices and parallel isolation.

**Complete when:** important guarantees remain visible, flaky/fragile causes have owners, and maintenance or execution improves without a known loss of evidence.
