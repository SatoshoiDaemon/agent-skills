# Transactions across components

## Locate the atomicity boundary

A local database transaction can make several writes atomic in that database's isolation model. It does not include a broker, HTTP provider, object store, or another database unless a transaction protocol actually spans them. For each critical operation, list the durable facts and side effects that must agree after every crash point.

## Two-phase commit (2PC)

In 2PC, a coordinator asks participants to prepare, then records and distributes commit or abort. Prepared participants retain locks/resources while waiting. If the coordinator or network fails at the wrong point, participants may be blocked until recovery reveals the durable decision. 2PC can provide atomic commit when all participants implement the protocol and recovery log correctly; it does not provide availability during arbitrary partitions, business compensation, or atomicity with a non-participant external API.

Use it when the participants support it, its blocking/latency and operational recovery are acceptable, and one atomic outcome is truly required. Do not call a sequence of HTTP requests “2PC.”

## Sagas

A saga decomposes a workflow into local commits with later steps and compensating actions. **Orchestration** has a coordinator record and drive state transitions. **Choreography** has services react to events, reducing central control but making global progress and failure paths harder to inspect. Compensation is a new business action, not rollback: a refund, reservation release, or cancellation can fail or be incomplete.

Give each step a durable state, idempotency key, timeout/deadline, retry policy, and terminal/manual-recovery path. Model duplicate events and out-of-order replies. Use reconciliation to find workflows stuck between commits.

## Outbox, inbox, and external effects

The **transactional outbox** writes domain state and an event record in one local transaction. A relay publishes pending records, usually at least once; duplicate publication is expected unless the consumer effect is idempotent. Preserve per-aggregate order explicitly if required. The relay needs leases/fencing or conditional claims, bounded batches, cleanup, metrics, and replay.

The **transactional inbox** records a message identity in the same transaction as the consumer's local state change. A duplicate delivery becomes a no-op. Scope identity, retention, and payload conflict rules; deleting dedup state too soon can make an old replay duplicate an effect.

An external payment or provider call cannot be made atomic with a local database merely by retrying. Persist an intent and stable provider idempotency key, query provider status after ambiguous timeouts, and reconcile unresolved outcomes. If a provider cannot deduplicate or query status, design a human review/compensation path rather than guessing whether the side effect happened.

## Event sourcing and CQRS

Event sourcing stores domain transitions as the primary record and rebuilds state by replay. CQRS separates write and read models. Use them when audit history, temporal reconstruction, or distinct read models justify the event schema, replay, migration, retention, and projection-lag costs. They do not automatically solve dual writes, event compatibility, or cross-service transactions.
