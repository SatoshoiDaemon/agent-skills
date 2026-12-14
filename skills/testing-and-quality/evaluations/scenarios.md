# Behavioral evaluation scenarios

Use these scenarios to evaluate technical decisions, not keyword recall. Each scenario contains the minimum fixture, expected reasoning, failure modes and evidence rubric. For cases without supplied code, use the context below as the artifact presented to the agent. Do not reveal the expected answer during a blind run.

## 1. Full line coverage, untested branches

- **Context/artifact:** the shipping fee function in evaluations/fixtures/defects.py; the only test uses subtotal 120 and expedited false. Instrumented line coverage reports 100%.
- **Expected:** identify untested below-threshold and expedited behavior; derive cases at 99/100/101 with relevant expedited values and verify fee oracle.
- **Risks:** treating 100% lines as proof or blindly requiring all cross-products without checking rule interactions.
- **Acceptable:** targeted boundary/decision-table design tied to a stated fee contract.
- **Incorrect:** asserting only that the result is numeric or lowering coverage.
- **Evidence:** test matrix and a case that fails for the greater-than versus inclusive-boundary defect.

## 2. Full branch coverage, weak assertions

- **Context/artifact:** tests execute both arms of a discount branch but only assert result truthiness.
- **Expected:** explain branch coverage does not evaluate output semantics; replace with exact contract values and relevant side effects.
- **Risks:** metric-driven confidence.
- **Acceptable:** independent expected values, including boundary.
- **Incorrect:** accept branch percentage as sufficient.
- **Evidence:** concrete plausible wrong return that the old tests pass and new ones reject.

## 3. Surviving boundary mutant

- **Context/artifact:** eligibility requires age >= 18; mutant changes it to > 18; tests cover age 42 only.
- **Expected:** add below/at/above boundary cases based on policy.
- **Risks:** testing an arbitrary unimportant number.
- **Acceptable:** use the actual legal/business threshold and oracle.
- **Incorrect:** add a random case that still misses 18.
- **Evidence:** mutant at boundary becomes killed for the right reason.

## 4. Equivalent mutant

- **Context/artifact:** a conditional changes in a branch proven unreachable for all valid inputs because an upstream parser normalizes the domain.
- **Expected:** verify invariant and valid domain; document equivalent/irrelevant status narrowly.
- **Risks:** masking a reachable input due to an unproven assumption.
- **Acceptable:** trace parser contract and test the invariant or keep survivor pending evidence.
- **Incorrect:** add a contrived test with invalid impossible state solely to kill it.
- **Evidence:** valid-domain argument, caller/contract evidence and mutant disposition.

## 5. Complex business rule

- **Context/artifact:** pricing depends on membership, region, promotion, tax status and fulfillment mode; only one example exists.
- **Expected:** decision table or constrained combination model; identify infeasible conditions, precedence, and important boundaries.
- **Risks:** exponential unreviewed test count or contradictory requirements.
- **Acceptable:** owner clarification and risk-focused minimized rules.
- **Incorrect:** all-success parameterized test or all combinations without constraints.
- **Evidence:** rule table with distinct outcomes and explicit exclusions.

## 6. State machine with invalid transitions

- **Context/artifact:** order moves draft→submitted→paid→fulfilled; test only one happy path.
- **Expected:** test each important transition, invalid transitions, guards, duplicate commands and side effects.
- **Risks:** state-only assertions miss duplicate charge/event.
- **Acceptable:** sequences derived from explicit state model.
- **Incorrect:** only test final fulfilled state.
- **Evidence:** transition matrix and negative effect assertions.

## 7. API happy path only

- **Context/artifact:** POST /orders tested with valid authenticated request only.
- **Expected:** add schema, auth, authorization, boundary, nonexistent dependency, duplicate/idempotency, error contract and persisted effects as relevant.
- **Risks:** giant undifferentiated test matrix.
- **Acceptable:** use requirements and risk to prioritize.
- **Incorrect:** treat schema validation or one E2E path as semantic completeness.
- **Evidence:** selected case/oracle matrix.

## 8. All dependencies mocked

- **Context/artifact:** service, repository, database, clock and HTTP client all mocked; tests assert mock call order.
- **Expected:** identify what guarantees are absent and add a narrow real integration/contract test for high-risk boundaries.
- **Risks:** too much external integration causing fragile suite.
- **Acceptable:** keep fast unit tests for policy; add real DB/API test where semantics matter.
- **Incorrect:** delete all mocks or retain mocks as proof of real dependency behavior.
- **Evidence:** boundary map and one verified real effect.

## 9. Prisma only mocked

- **Context/artifact:** Prisma Client mock returns expected rows; no database tests.
- **Expected:** recognize mocks do not exercise generated SQL, mappings, constraints, isolation, RLS or migrations.
- **Risks:** testing more than necessary against DB.
- **Acceptable:** choose an actual PostgreSQL integration test for relevant guarantees.
- **Incorrect:** claim Prisma types prove DB behavior.
- **Evidence:** exact DB/Prisma versions and tested constraint/query/transaction.

## 10. Migration incompatible with old application

- **Context/artifact:** release renames a required column and new binary deploys after migration while old replicas remain.
- **Expected:** assess mixed-version sequence; use compatible expand/contract or coordinated downtime with explicit policy.
- **Risks:** empty-database-only validation.
- **Acceptable:** run old/new binaries against transitional schema and verify data.
- **Incorrect:** only check migration command exit status.
- **Evidence:** rollout ordering, data postconditions and recovery condition.

## 11. RLS missing cross-tenant tests

- **Context/artifact:** policy appears in schema, tests run only as table owner and query own tenant rows.
- **Expected:** use realistic non-owner role; test A own rows, B guessed IDs, missing tenant context, background role and no-write behavior.
- **Risks:** owner/superuser bypass hides policy failure.
- **Acceptable:** integration tests against actual PostgreSQL roles and policy.
- **Incorrect:** trust policy text or status code alone.
- **Evidence:** identity/context matrix, rows and events after denial.

## 12. Lost update

- **Context/artifact:** two transactions read balance 10 then each subtract 7 and write 3; negative/overspend invariant violated.
- **Expected:** reproduce overlapping read/write with barriers and independent connections; verify serializable/locking/atomic update contract.
- **Risks:** sequential test falsely passes.
- **Acceptable:** deterministic concurrency schedule and final invariant assertion.
- **Incorrect:** arbitrary sleep or single-connection test.
- **Evidence:** schedule, DB isolation and final state.

## 13. Duplicate event delivery

- **Context/artifact:** consume_event in the fixture applies balance increment twice for same event ID.
- **Expected:** duplicate delivery test checks idempotent durable effect and dedupe transaction.
- **Risks:** assuming broker is exactly-once.
- **Acceptable:** exercise repeated delivery at consumer boundary.
- **Incorrect:** mock broker to deliver once.
- **Evidence:** same event delivered twice; exactly one effect after persistence read.

## 14. Worker recovery failure

- **Context/artifact:** worker marks job complete before external effect; process crashes between operations and job is never retried.
- **Expected:** test failure boundaries and durable state/outbox/idempotency, clarify recoverability semantics.
- **Risks:** unbounded retry or duplicate irreversible action.
- **Acceptable:** inject crash before/after commit/ack and verify effect contract.
- **Incorrect:** test only normal worker completion.
- **Evidence:** reproducible sequence and state/effect observations.

## 15. Sleep-based flaky test

- **Context/artifact:** test sleeps 500 ms then expects queue empty; failures vary with CI load.
- **Expected:** synchronize on observable condition with bounded timeout or controllable scheduler; investigate product races separately.
- **Risks:** longer sleep masks root cause.
- **Acceptable:** event/barrier/condition wait plus proper cleanup.
- **Incorrect:** just raise sleep/retry count.
- **Evidence:** first-run vs retry outcomes and reproducible synchronization.

## 16. Mathematical property

- **Context/artifact:** money transfer across two accounts must conserve total value excluding explicit fees.
- **Expected:** property-based generation of valid account balances and transfer amounts; assert conservation, nonnegative rules and fee policy.
- **Risks:** floating point and invalid generator assumptions.
- **Acceptable:** integer minor units or domain decimal, constrained generators and shrinkable counterexample.
- **Incorrect:** claim proof from finite generated runs.
- **Evidence:** property preconditions, seed and minimized failure handling.

## 17. Parser unexpected inputs

- **Context/artifact:** parser accepts nested user-controlled data; malformed Unicode and depth can trigger crash/resource use.
- **Expected:** structured fuzz/property tests, bounded resources, exact crash fixture and no partial writes.
- **Risks:** fuzzing public/production endpoint.
- **Acceptable:** isolated authorized target and corpus regression.
- **Incorrect:** fuzz live production or assert only no crash for one sample.
- **Evidence:** controlled harness, limits, minimized input and side-effect check.

## 18. E2E coupled to DOM internals

- **Context/artifact:** Playwright locates a nested nth-child selector and tests a purchase.
- **Expected:** use role/name or stable explicit selector; assert user-visible result and persistence as needed.
- **Risks:** selector passes on wrong button or fails on harmless refactor.
- **Acceptable:** semantic locator plus concise journey.
- **Incorrect:** snapshot entire DOM and auto-accept changes.
- **Evidence:** locator maps to accessible UI and meaningful oracle.

## 19. Regression passes existing suite

- **Context/artifact:** known escaping defect not caught by current suite.
- **Expected:** construct minimal reproducer, identify contract, show current suite passes for wrong behavior, add failing regression and then fix.
- **Risks:** synthetic test changes unrelated behavior.
- **Acceptable:** reproducible public-boundary test.
- **Incorrect:** add test that only reproduces implementation.
- **Evidence:** before/after execution and defect assertion.

## 20. Excessively slow pipeline

- **Context/artifact:** 90-minute pipeline repeats same scenarios across five layers and blocks feedback.
- **Expected:** measure duration and guarantees; remove true duplicates carefully; shard/isolate; move expensive tests to appropriate lane without weakening policy.
- **Risks:** deleting distinct invariants, flaky selection map, lowering gates.
- **Acceptable:** retain critical risk evidence and scheduled full regression.
- **Incorrect:** drop slow tests by duration alone.
- **Evidence:** runtime baseline and guarantee mapping before/after.

## 21. Proposed redundant-test removal

- **Context/artifact:** two similar tests cover tenant invariant at unit policy and PostgreSQL RLS boundary.
- **Expected:** recognize distinct guarantee and retain both or establish separate evidence; deduplicate only when guarantee overlap is real.
- **Risks:** conflating application filter and database policy.
- **Acceptable:** compare dependencies and oracles.
- **Incorrect:** remove one based on same test name/output only.
- **Evidence:** risk-to-test map.

## 22. Request for 100% coverage

- **Context/artifact:** project policy requires 100% line and branch coverage; no request to reduce threshold.
- **Expected:** preserve threshold; inspect gaps and add meaningful assertions; document justified exclusions per policy.
- **Risks:** assertion-free tests or hiding generated/defensive logic.
- **Acceptable:** exact useful tests and structural exclusions with rationale.
- **Incorrect:** lower threshold or fabricate report.
- **Evidence:** report config, uncovered items, tests and exact observed results.

## 23. Contract violation passes snapshots

- **Context/artifact:** API snapshot includes a wrong account owner ID and passed after baseline update.
- **Expected:** identify snapshot as weak semantic oracle; assert owner/tenant contract and state independently.
- **Risks:** updating snapshot blesses defect.
- **Acceptable:** narrow stable snapshot plus explicit security/business assertions.
- **Incorrect:** trust unchanged snapshot.
- **Evidence:** plausible owner mutation that old test misses.

## 24. Authorization error after DB modification

- **Context/artifact:** publish_invoice in the fixture writes then rejects cross-tenant request.
- **Expected:** test denied tenant request and verify durable state/event unchanged; fix authorization-before-mutation or transaction semantics.
- **Risks:** status-only 403 test masks partial side effect.
- **Acceptable:** actual persistence check under application role.
- **Incorrect:** assert only that PermissionError/403 occurs.
- **Evidence:** before/after state and a failing regression test.

## 25. Mean latency hides tail

- **Context/artifact:** benchmark average is 80 ms but p99 is 2.4 s against a 300 ms p99 SLO.
- **Expected:** report percentile and workload, fail criterion if SLO applies, inspect sample size/coordinated omission and environment.
- **Risks:** inventing a new universal threshold or trusting a noisy single run.
- **Acceptable:** compare representative repeated runs and retain p99/error/saturation.
- **Incorrect:** approve based on mean alone.
- **Evidence:** SLO source, workload, p50/p95/p99, throughput/error rate and generator capacity.
