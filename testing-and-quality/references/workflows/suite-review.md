# Suite review workflows

## Audit an existing suite

**Activate when:** asked whether the suite is trustworthy or a release/change needs a qualitative review.

**Inputs:** requirements, source and test inventory, CI configuration, coverage/mutation/test reports, known incidents, tool versions and environment.

**Read:** [test-suite audit](../test-suite-audit.md), [coverage](../coverage-engineering.md), [assertions](../assertion-quality.md), [anti-patterns](../anti-patterns.md); use the [audit template](../../assets/templates/test-suite-audit.md).

**Procedure:** map requirements, invariants and risks; inspect oracles, setup and doubles; identify unexercised dependencies and critical branches; inspect failures/skips/retries; test a plausible escaping defect; classify findings with evidence and validation.

**Decision criteria:** distinguish confirmed defect, missing guarantee, weak assertion, coverage gap, excessive coupling, flakiness risk, redundancy candidate, infrastructure limitation and hypothesis.

**Risks:** inferring quality from test count or one percentage; declaring a defect without evidence; overgeneralizing from a small sample.

**Validation:** reproduce material findings, inspect affected test code, and state what reports or requirements were unavailable.

**Complete when:** findings include evidence, risk, escaping defect example, correction and validation method; no arbitrary composite score is used.

## Correct a weak assertion

**Activate when:** a test passes despite plausible incorrect behavior or asserts only call count, truthiness, status, absence of throw or a broad snapshot.

**Inputs:** requirement/contract, current test, SUT boundary, side effects and plausible mutant/defect.

**Read:** [assertion quality](../assertion-quality.md), [test design](../test-design.md), [mutation testing](../mutation-testing.md) if a report exists.

**Procedure:** identify the behavior the test claims; invent a plausible wrong result; check whether the current oracle rejects it; obtain an independent expected value or invariant; assert the result and relevant persistence/effects; add negative/no-side-effect checks where applicable.

**Decision criteria:** retain interaction assertions only if the interaction is itself a required boundary guarantee. Prefer semantics over implementation details.

**Risks:** overspecifying internal structure, encoding production logic into expected value, or adding assertions unrelated to scenario.

**Validation:** run the revised test; if feasible, temporarily demonstrate that the plausible defect or mutant now fails, then restore production code.

**Complete when:** the test has an independently justified oracle and fails for the identified plausible defect.

## Identify overmocking

**Activate when:** a suite mocks most dependencies or integration defects routinely escape.

**Inputs:** mock setup, production boundary map, provider docs, available local services and risk.

**Read:** [test doubles](../test-doubles.md), [integration testing](../integration-testing.md), [database testing](../database-testing.md).

**Procedure:** list dependencies and which guarantees each mock replaces; compare mock assumptions to actual contracts; identify a narrow high-risk boundary; add a real dependency or contract test for that guarantee; preserve fast policy tests with doubles; contract-test a fake when practical.

**Decision criteria:** a mock may remain where dependency behavior is not the target and is independently verified. Replace it when its semantics are part of the guarantee under test.

**Risks:** introducing slow/brittle external tests unnecessarily, or assuming an emulator perfectly matches a provider.

**Validation:** run both focused unit and boundary test; verify observable state or provider response rather than just a call.

**Complete when:** each high-risk dependency behavior has appropriate evidence and mocks no longer make the claimed result inevitable.

## Review tests during code review

**Activate when:** reviewing a code change and its added/modified tests.

**Inputs:** diff, requirements, risk, test commands, relevant reports and implementation context.

**Read:** relevant references above and [test strategy template](../../assets/templates/test-strategy.md).

**Procedure:** identify intended behavior; inspect oracle independence and failure reason; check boundaries, negative paths, side effects and isolation; verify tests fail against a meaningful fault when practical; run focused checks when they materially clarify a finding and are safe for the environment.

**Decision criteria:** comment on actionable behavior gaps, not preferred syntax or style unless it changes reliability or meaning.

**Risks:** confusing an unverified hypothesis with a defect; running destructive, expensive or external tests against an uncontrolled environment.

**Validation:** tie each comment to a reproducible scenario or code path.

**Complete when:** review findings are concise, prioritized and grounded; if no actionable gaps are found, say which evidence was reviewed.
