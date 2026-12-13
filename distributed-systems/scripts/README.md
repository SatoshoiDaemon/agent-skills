# Local tools

All commands use Python 3.10 or later and only the standard library. They read JSON from a file or standard input, write one structured JSON document to standard output, make no network calls, and do not modify files. Set a seed to reproduce randomized fault, retry, and queue schedules.

From this directory, use:

    python -m ds_tools COMMAND --input ../examples/EXAMPLE.json

Use --input - or omit the option to read standard input. The top-level response has tool, version, and result keys. Invalid JSON, unsupported schemas, and validation errors return a JSON error object and exit status 2. Help is available with python -m ds_tools --help.

## Commands

| Command | Input contract | What it models |
| --- | --- | --- |
| fault-sim | seed; messages with id/src/dst/at; optional process failures, partitions, and per-link probabilities/delays | Deterministic discrete-event delivery, process crash/recovery, drop, duplicate, delay, partition, defer, and reordering via delay jitter. |
| queue-sim | messages with id/at/service_time/failures/ack_failures; consumers, groups, visibility, retry, and backlog settings | Work queue delivery, redelivery, effects, ack loss, retries, dead letters, consumer groups, and reject/block backpressure. |
| idempotency | operations with id/key/effect; effects are add, set, or append; optional submitted sequences | Deduplication by key, conflicting reuse, and bounded permutation generation (at most 1000 orders). |
| consistency | model is linearizability or sequential; completed register read/write history with start/end/client | Bounded serial-order search for one or more single-value registers. Maximum 24 operations, default 22; max_search_states defaults to 250000 and is capped at one million. |
| partitioning | keys as strings or {key, weight}; old_shards/new_shards; strategies | Hash, weighted range, 64-vnode consistent hash, and rendezvous placement; skew and estimated moved weight. |
| retry | requests (maximum 100000), arrival rate, outage, max_attempts, delays, jitter, optional retry_budget_fraction | Seeded retry schedule, amplification, retry budget suppression, and rate buckets; total simulated attempts are limited to one million. |
| capacity | arrival rate, concurrency, mean service time; optional backlog, outage, recovery capacity, limits | Fluid throughput, utilization, backlog, concurrency target, and drain estimate. |
| state-machine | initial state; transitions with when/set/add; invariants with holds; optional terminal predicate | Breadth-first exploration using the small expression DSL; bounded by max_states and max_depth. |
| failure-matrix | components, failure modes, optional responses | A component/fault matrix with unresolved impacts explicitly marked unspecified. |

## Input details

- **fault-sim:** each message has id, src, dst, optional at and payload. A link key is source-arrow-destination (for example api->worker); link values accept drop_probability, duplicate_probability, max_delay, reorder_probability, and reorder_window. A partition has start, end, disjoint node groups, and mode drop or defer. A process failure has node, start, mode crash-stop or crash-recovery; recovery mode drop or defer is available, and crash-recovery requires end. Sends from a down source are dropped; in-flight messages may still arrive.
- **queue-sim:** each message accepts id, at, service_time, failures, ack_failures, and effect_key. Top-level options include consumer_groups, consumers, concurrency_per_consumer, visibility_timeout, max_attempts, retry_base_delay, retry_max_delay, jitter, max_backlog, producer_mode, and deduplicate_effects. One task copy is created per consumer group. Backpressure can reject a publication or poll until capacity is available.
- **idempotency:** an effect has type add, set, or append, a field, and a value. A sequence is a list of operation ids; the tester records deduplicated and non-deduplicated states and flags reuse of a key with a different effect.
- **consistency:** each operation has id, client, start, end, type read or write, key, and either result or value. The initial state is a key/value object. A witness order means the input history satisfies the requested model; status incomplete means search limits prevented a conclusion.
- **partitioning:** weight is a non-negative approximation of hot-key load or bytes. Strategy names are hash, range, consistent, and rendezvous. old_shards and new_shards define the movement comparison.
- **retry:** retry_budget_fraction is a count of extra attempts allowed per initial request, so 1 means at most one retry per original request across the modeled run. Jitter is none, full, equal, or decorrelated.
- **capacity:** mean_service_time_seconds and arrival_rate_per_second define a fluid estimate. outage_service_capacity_per_second describes service that remains during the outage; recovery_capacity_per_second can override the normal concurrency estimate.
- **state-machine:** expression values can be JSON scalars, variable references written as $name, or one-operator objects. Operators are eq, ne, lt, le, gt, ge, add, sub, mul, and, or, not, and implies. A transition's set expressions read the old state; add applies numeric deltas. terminal is an optional predicate for expected end states.
- **failure-matrix:** each failure has a mode and optional component/symptom. A response is keyed by component and mode and may provide impact, detection, recovery, guarantee, evidence, and owner.

The linked fixtures are the complete runnable examples for the command schemas: [fault-sim](../examples/fault-sim.json), [queue-sim](../examples/queue-sim.json), [idempotency](../examples/idempotency.json), [consistency](../examples/consistency.json), [partitioning](../examples/partitioning.json), [retry](../examples/retry.json), [capacity](../examples/capacity.json), [state-machine](../examples/state-machine.json), and [failure-matrix](../examples/failure-matrix.json).

## Important model limits

- fault-sim does not implement TCP, routing, consensus, retries, or process recovery logic. Process-failure entries model endpoint availability only; partitions use declared node groups. Events beyond duration remain pending.
- queue-sim uses configured service time and failure counts, not measured distributions. Its idealized local dedupe ledger does not establish atomicity with an external effect. It does not emulate broker persistence, broker-specific ordering, batching, or exact prefetch rules.
- idempotency models local in-memory effects. It cannot prove an external provider honors a key, or that effect and dedupe record commit atomically.
- consistency checks only successful completed read/write histories. Sequential consistency preserves per-client order; linearizability also constrains non-overlapping operation intervals. Timestamp quality matters. State/search limits can produce an incomplete result rather than valid or invalid. This is not a general Jepsen replacement.
- partitioning weights are a key-load proxy, not bytes or network cost. The virtual-node count is fixed. Real migration behavior requires a live write/copy/cutover model.
- retry and capacity outputs use simplifying workload assumptions. They are not SLO or production-capacity guarantees.
- state-machine verification is exhaustive only for the supplied finite state graph and bounded limits. An incomplete search is labeled incomplete. The DSL is not TLA+.
- failure-matrix output does not invent recovery behavior. Rows without a matching response must be completed by an engineer.

Inputs contain workload data. Review output before sharing it. The tools do not upload it.
