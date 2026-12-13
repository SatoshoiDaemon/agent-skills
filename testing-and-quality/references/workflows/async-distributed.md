# Async and distributed workflows

## Test concurrency

**Activate when:** operations overlap, a shared invariant can be raced, or a bug depends on scheduling.

**Inputs:** concurrent commands, atomicity/ordering requirements, persistence/lock semantics, topology and known race window.

**Read:** [concurrency and distributed systems](../concurrency-distributed-systems.md), [database testing](../database-testing.md).

**Procedure:** define the invariant and relevant history; provision independent workers/connections; pause them at controlled barriers; execute conflicting operations; release in selected orders; verify outcomes and final state.

**Decision criteria:** use deterministic coordination for known interleaving; use randomized scheduling as supplemental exploration, not sole regression reproduction.

**Risks:** testing on one connection, relying on sleeps, asserting only response codes, or creating non-reproducible overload.

**Validation:** persist the schedule/seed; repeat the exact schedule; run a broader safe suite.

**Complete when:** required atomicity/order property is tested under the relevant concurrency mechanism and remaining schedule limits are stated.

## Test distributed systems and workers

**Activate when:** retries, leases, at-least-once delivery, outbox, broker ordering, partial failure, worker recovery or shutdown matter.

**Inputs:** transport delivery/ack semantics, persistence boundary, idempotency rules, lease timing, failure injection points and recovery objective.

**Read:** [concurrency and distributed systems](../concurrency-distributed-systems.md), [integration testing](../integration-testing.md), [test data and flakiness](../test-data-flaky-tests.md).

**Procedure:** inject duplicate/out-of-order event; fail worker before/after commit and acknowledgment; advance controlled lease clock; restart competing worker; inspect durable state, outbox, acknowledgments and externally visible effects.

**Decision criteria:** define exactly which layer guarantees uniqueness, order or retry. Model effect-level idempotency; do not claim exactly-once from broker behavior alone.

**Risks:** external irreversible effect, stale lease owner, unbounded retry, non-isolated broker topic or fake clock not wired to all components.

**Validation:** verify the failure schedule is reproducible and no duplicate/lost effect occurs under stated contract.

**Complete when:** delivery, recovery and partial-failure semantics are clear and tested; unsupported topology assumptions are documented.
