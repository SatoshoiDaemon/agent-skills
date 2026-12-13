# Test-suite quality audit

Use this workflow when asked to assess an existing test suite or when its reliability is genuinely in question. An audit is evidence gathering, not a scorecard.

## Evidence to inspect

- Requirements, invariants, API contracts, states, transitions, threat model, operational SLOs and historical defects.
- Test inventory, names, source scope, assertions, fixtures, doubles, skips, retries, timeouts and cleanup.
- Coverage maps and changed-code gaps, mutation reports and test execution reports when available.
- Dependencies exercised in integration tests and exact DB, browser, broker, runtime and tool versions.
- CI selection, order, sharding, flakiness history, test duration and artifact retention.

## Audit questions

1. Which requirements, invariants, behaviors, states and risks have traceable tests?
2. Which important branches, negative paths, boundaries, authorization pairs, failure outcomes and transitions lack evidence?
3. Which tests have weak, shared, permissive, tautological or absent oracles?
4. Which tests mock the behavior they claim to verify or depend on private structure?
5. Which real dependencies and versions are never exercised?
6. Which tests are redundant in the guarantee they provide, fragile, nondeterministic, order-dependent or costly to diagnose?
7. Which regressions can plausibly pass today? Demonstrate with a surviving mutant, targeted fault injection or code-based counterexample where practical.
8. Which tests offer confidence disproportionate to maintenance and runtime cost?

## Finding format

Use a specific type: Confirmed defect, Missing behavioral guarantee, Weak assertion, Coverage gap, Excessive coupling, Flakiness risk, Redundancy candidate, Test infrastructure limitation, or Unverified hypothesis.

Each finding contains:

- Evidence: file/test/report lines or a reproducible command/result.
- Affected tests and the requirement, invariant, behavior or risk.
- Risk and affected boundary.
- A concrete defect that could pass the current suite.
- Recommended correction with a suitable oracle and scope.
- Validation method and any unresolved limitation.

Do not call a concern a defect without a reproducible failure or direct evidence. Mark assumptions and hypotheses as such. Avoid arbitrary weighted scores. Summarize the highest-risk evidence and agreed next actions, not an ungrounded percentage.

## Audit conclusion

State what the inspected evidence supports, what was not available, which critical risks remain, and recommended work ordered by impact and cost. Distinguish structural checks (frontmatter, parser support, trace links) from empirical behavioral evaluation (whether tests fail for real defects).
