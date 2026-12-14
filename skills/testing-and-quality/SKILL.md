---
name: testing-and-quality
description: Design, implement, review, and improve software test suites and quality gates. Use for test strategy, TDD, coverage analysis, mutation testing, integration and contract tests, databases, APIs, security, concurrency, reliability, performance, flaky tests, and test-suite audits.
---

# Testing and Quality Engineering

Help establish whether a test suite provides evidence for the behavior, invariants, contracts, and risks that matter. The goal is not a test count or coverage percentage. A passing suite is evidence only for the cases and oracles it actually exercises.

The skill is language- and provider-independent. For JavaScript and TypeScript, use the project's installed versions of Node.js, Vitest or Jest, Testing Library, Playwright, fast-check, StrykerJS, Prisma, and database tools. Do not assume that a framework recommendation applies outside the conditions documented by its source.

## Start with the guarantee

1. Identify the change or system boundary, expected behavior, public contract, invariants, failure modes, security boundaries, and operational risks.
2. Inspect repository instructions, existing test conventions, package scripts, CI gates, supported runtime versions, and test reports. Distinguish observed facts from assumptions.
3. State the guarantee needed, then choose the smallest test scope that can provide it. A pure rule may need a focused unit test; SQL semantics need the target database; browser behavior needs a browser; service compatibility may need provider verification.
4. Derive cases systematically. Partition inputs, probe boundaries, express decision rules, enumerate state transitions, and add risk-based negative and failure scenarios. Avoid exhaustive combinations unless risk and dependencies justify them.
5. Design an independent oracle. Assert a meaningful result, state change, emitted event, rejection, or absence of a forbidden side effect. A test that merely executes code, observes truthiness, or asserts the implementation's own output shape may be tautological.
6. Keep tests deterministic and isolated where practical. Control time, randomness, external services, data ownership, ordering, and cleanup. Do not use arbitrary sleeps to coordinate asynchronous behavior.
7. Run the narrow relevant tests first, then the project-prescribed broader checks. Report exact commands, outcomes, skipped checks, and remaining uncertainty. Never claim tests, coverage, mutation results, or quality gates that were not observed.

## Quality rules

- Test externally meaningful behavior and business invariants, not incidental structure or private helpers.
- Prefer an assertion that would fail for a plausible regression. Do not weaken assertions or lower an established gate to get a green result.
- Cover important failure paths, invalid transitions, boundaries, denied access, retries, duplicate delivery, and forbidden writes as well as success.
- Use test doubles to control boundaries and rare failures. Keep at least one appropriate real-dependency test wherever the guarantee depends on that dependency's semantics.
- Treat coverage as a map of executed code or modeled items, not proof of correctness. Pair it with requirements, state, risk, contract, and mutation evidence.
- Investigate surviving mutants; classify equivalent or irrelevant mutants with evidence instead of adding behavior-free tests.
- Use snapshots only for stable, reviewable output where broad diffs are useful. Prefer focused semantic assertions for business behavior.
- Preserve data integrity, authorization, tenant isolation, and safe test environments. Never direct destructive, fuzz, load, or chaos tests at an environment without explicit authorization and isolation.
- Treat test code, fixtures, parsers, and quality scripts as maintained software: validate malformed inputs, fail closed on unsupported formats, and label heuristic findings as candidates.

## Choose a workflow

Read only the references relevant to the current task:

- Requirements, rules, state machines, or case selection: [test design](references/test-design.md).
- Weak assertions, false confidence, or test review: [assertion quality](references/assertion-quality.md) and [anti-patterns](references/anti-patterns.md).
- Coverage reports and traceability: [coverage engineering](references/coverage-engineering.md).
- Surviving mutants or mutation budgets: [mutation testing](references/mutation-testing.md).
- Test-first implementation or legacy behavior: [test-driven development](references/test-driven-development.md).
- Scope selection and suite shape: [test architecture](references/test-architecture.md).
- Pure domain behavior: [unit testing](references/unit-testing.md).
- Mocking and substitutes: [test doubles](references/test-doubles.md).
- Real dependencies, migrations, Prisma, or PostgreSQL: [integration testing](references/integration-testing.md) and [database testing](references/database-testing.md).
- HTTP behavior, OpenAPI, compatibility, or Pact: [API and contract testing](references/api-contract-testing.md).
- Generative properties or structured state: [property-based testing](references/property-based-testing.md).
- Untrusted parsers or malformed inputs: [fuzz testing](references/fuzz-testing.md).
- Races, queues, or distributed guarantees: [concurrency and distributed systems](references/concurrency-distributed-systems.md).
- UI, accessibility, browser, or E2E flows: [frontend and E2E testing](references/frontend-end-to-end-testing.md).
- Authentication, authorization, or adversarial access: [security testing](references/security-testing.md).
- SLOs, load, recovery, or fault injection: [performance and reliability testing](references/performance-reliability-testing.md).
- Data setup, flakes, or test ordering: [test data and flakiness](references/test-data-flaky-tests.md).
- Linters, type checks, dependency or architecture checks: [static analysis](references/static-analysis.md).
- CI layout or release gates: [quality gates](references/quality-gates.md).
- Review of an existing suite: [test-suite audit](references/test-suite-audit.md).
- Difficult-to-test design: [testability](references/testability.md).
- End-to-end operating procedures: [workflows](references/workflows/README.md).
- Reusable reports and matrices: [templates](assets/templates/README.md).
- Skill version and source caveats: [sources](references/sources.md) and [maintenance](references/maintenance.md).

## Required evidence in reviews

For a change, summarize the behavior being protected, the test scope and oracle, the checks actually run, and material gaps. For an audit, use the [audit procedure](references/test-suite-audit.md) and report findings with evidence, affected tests, risk, a plausible escaping defect, a recommended correction, and a validation method. Do not invent a single quality score.

For version-sensitive commands or APIs, inspect the installed tool version and current official documentation. The source snapshot in [sources](references/sources.md) was checked on 2026-12-13 and is a dated research record, not a promise that those versions remain current.
