# Reliability and release workflows

## Investigate a flaky test

**Activate when:** test outcomes vary across runs, order, worker count or environment.

**Inputs:** raw reports, retries, seeds, worker count, machine/runtime, test state and flake history.

**Read:** [test data and flakiness](../test-data-flaky-tests.md), [concurrency](../concurrency-distributed-systems.md).

**Procedure:** preserve first-run failure; isolate test; vary order/parallelism safely; classify product race, test nondeterminism, infrastructure, timeout or cleanup; control clock/randomness/state; synchronize on conditions; add a regression reproducer; quarantine only with owner/deadline.

**Decision criteria:** increase timeout only when timing budget was demonstrably too low; do not use retry-passed as proof of stability.

**Risks:** masking intermittent product defects, unbounded quarantine, production data or shared-resource instability.

**Validation:** rerun the exact reproducer, then repeated/parallel suite under relevant conditions; compare first-run outcomes.

**Complete when:** root cause is corrected or a bounded quarantine has owner, due date and reintegration criteria.

## Assess release risk

**Activate when:** preparing a release, migration, rollout or high-risk change.

**Inputs:** release diff, critical requirements, incidents, SLOs, suite reports, open defects, deployment topology, rollback/recovery plan.

**Read:** [audit](../test-suite-audit.md), [quality gates](../quality-gates.md), security, database, performance references as relevant; use [release assessment template](../../assets/templates/release-quality-assessment.md).

**Procedure:** map changed components to high-impact behavior and dependencies; review critical tests, contracts, security boundaries, migrations, performance/resilience evidence and known flakes; confirm artifacts and exact versions; record unverified risks and rollback/stop conditions.

**Decision criteria:** compare evidence to project policy and SLOs; do not invent a pass threshold or imply a green suite proves release safety.

**Risks:** missing artifact, stale test selection, release mismatch from tested commit, unsupported migration coexistence or test environment not representative.

**Validation:** verify commit/build identity and required gates; ask owners only for concrete policy gaps.

**Complete when:** release evidence and remaining risks are reviewable, with mitigation and owner for unresolved critical issues.

## Configure quality gates

**Activate when:** adding/changing CI checks, thresholds, sharding or test selection.

**Inputs:** existing policy, suite duration/flakes, dependency graph, data isolation, SLO/security needs, CI capacity.

**Read:** [quality gates](../quality-gates.md), [coverage engineering](../coverage-engineering.md), [mutation testing](../mutation-testing.md).

**Procedure:** preserve existing required gates; measure costs; order fast actionable checks early; select tests by reliable dependency mapping; retain full/scheduled checks; capture redacted artifacts; pilot a gate and evaluate failures; document owners and waivers.

**Decision criteria:** threshold and blocking status must follow project policy; no threshold lowering solely to accept current failure.

**Risks:** flaky gate, unreliable affected-test map, cost spikes, missing downstream consumer, secret leakage in artifacts.

**Validation:** run representative PR scenarios and verify pass/fail/skip behavior and artifact retention.

**Complete when:** gate has clear purpose, reliable inputs, failure owner, recovery process and measurable operating cost.

## Improve testability

**Activate when:** hidden state, global time/randomness, side effects or coupling make a guarantee hard to test.

**Inputs:** behavior boundary, current dependencies/state lifecycle, intended guarantee, design constraints and actual pain.

**Read:** [testability](../testability.md), [test doubles](../test-doubles.md), relevant unit/integration references.

**Procedure:** identify hidden dependency or mixed responsibility; propose the smallest seam that clarifies ownership; keep domain rule observable; inject deterministic clock/randomness only through meaningful boundary; preserve a real integration path; compare code complexity before/after.

**Decision criteria:** abstraction should improve clarity, correctness or maintainability in addition to test access.

**Risks:** mock-oriented architecture, duplicate business logic in fake, production-only branches or exposing private methods.

**Validation:** exercise the desired behavior with the new seam and verify real adapter/integration still works.

**Complete when:** a previously hard-to-observe guarantee is testable without an artificial test-only behavior path.
