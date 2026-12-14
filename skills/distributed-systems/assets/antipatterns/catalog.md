# Antipattern catalog

Each entry explains the failure mechanism and an evidence-based alternative. Do not repair a distributed design by adding a fashionable mechanism without first recovering the invariant and requirement.

## Distributed monolith

**Tags:** service boundaries, synchronous coupling, deployment

- **Problem resolved:** The antipattern attempts code ownership or scaling by splitting components.
- **Context:** Services deploy separately but call one another synchronously for ordinary request paths or share release-critical state.
- **Preconditions:** There is no genuine independent ownership or failure boundary; network calls add more coupling than the split removes.
- **Guarantees offered:** None beyond whatever local components independently provide.
- **Guarantees not offered:** Independent deployability, failure isolation, or local latency.
- **Fault model:** Partial service outage, latency, incompatible deploy, discovery failure, connection exhaustion.
- **Trade-offs:** Small teams may get little isolation but pay cross-service coordination and operational load.
- **Operational cost:** Distributed tracing, multi-service releases, on-call ownership, compatibility, network capacity, local development.
- **Simpler alternatives:** Modular monolith with explicit boundaries; split only the component with a measured scaling, security, availability, or ownership need.
- **Implementation example:** An endpoint synchronously calls six internal services to assemble one response and cannot degrade if any dependency is slow.
- **Known failure modes:** Cascading timeouts, fragile deploy order, chatty calls, distributed transactions, hidden shared database schema.
- **Validation strategy:** Measure dependency graph, tail latency, release coupling, and failure blast radius; test a dependency outage and propose the smallest boundary that isolates a real constraint.
- **References:** [Google SRE, Addressing Cascading Failures](https://sre.google/sre-book/addressing-cascading-failures/); [DDIA, 2nd edition](https://www.oreilly.com/library/view/designing-data-intensive/9781098119058/).

## Unprotected dual writes

**Tags:** database, queue, external effect, event loss

- **Problem resolved:** Attempts to keep two systems synchronized with two independent writes.
- **Context:** A command commits a database change and separately publishes a message or calls a provider.
- **Preconditions:** There is no shared atomic transaction and no durable reconciliation protocol.
- **Guarantees offered:** Neither write is guaranteed to match the other's outcome.
- **Guarantees not offered:** Atomicity, no lost event, or no duplicate external action.
- **Fault model:** Crash between writes, timeout after a remote commit, publish ack loss, partial network.
- **Trade-offs:** Short code path hides a failure window with potentially irreversible consequences.
- **Operational cost:** Incident reconciliation, manual repair, missing-event detection, duplicate compensation.
- **Simpler alternatives:** Transactional outbox/inbox; provider idempotency key and status query; one system of record.
- **Implementation example:** Update a payment row, commit, then publish PaymentCaptured; process crashes between the two.
- **Known failure modes:** State changed with no event; event exists with no corresponding state; blind retry duplicates effect.
- **Validation strategy:** Crash after every write and before every acknowledgement; compare durable state and emitted events, not just returned status.
- **References:** [AWS transactional outbox guidance](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html).

## Unlimited retries

**Tags:** overload, outage, retry storm

- **Problem resolved:** Hides transient failures by repeating indefinitely.
- **Context:** Requests retry at one or more layers without a total deadline or attempt budget.
- **Preconditions:** None; this behavior often appears through defaults and nested clients.
- **Guarantees offered:** More attempts, not eventual success.
- **Guarantees not offered:** Bounded latency, stable load, or safe repeated effects.
- **Fault model:** Dependency slow or unavailable; caller and worker pools remain alive and continue retrying.
- **Trade-offs:** Can turn a partial outage into total saturation and delay recovery.
- **Operational cost:** Amplified requests, exhausted threads/connections, noisy logs, quota overrun.
- **Simpler alternatives:** One bounded retry policy with backoff, jitter, retry budget, deadline, and idempotency; fail fast where safe.
- **Implementation example:** Client retries five times, gateway retries five times, and worker retries five times, yielding up to 125 downstream attempts.
- **Known failure modes:** Retry storm, thundering herd, replay of non-idempotent operation, retry queue grows without bound.
- **Validation strategy:** Simulate a dependency outage and recovery; calculate worst-case amplification and verify the budget stops retries before resource exhaustion.
- **References:** [AWS timeouts, retries, and jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/); [Google SRE, Addressing Cascading Failures](https://sre.google/sre-book/addressing-cascading-failures/).

## Excessive synchronous dependencies

**Tags:** RPC, latency, cascading failure

- **Problem resolved:** Attempts to compose a feature by calling every owner in real time.
- **Context:** A user-facing request waits serially on services whose results are not all needed for the immediate decision.
- **Preconditions:** The path has no end-to-end deadline, bulkhead, degraded response, or asynchronous alternative.
- **Guarantees offered:** Results reflect whichever dependencies answered before timeout.
- **Guarantees not offered:** Bounded tail latency or independent availability.
- **Fault model:** One slow dependency occupies caller resources and causes queueing in upstream services.
- **Trade-offs:** Fresh synchronous data at the cost of compounded latency and outage risk.
- **Operational cost:** More RPC capacity, tracing, timeouts, retries, and coordinated deploys.
- **Simpler alternatives:** Local transaction, materialized read model, cache with age disclosure, or background workflow where eventual result fits.
- **Implementation example:** Checkout waits for recommendation, analytics, and profile services before accepting a payment.
- **Known failure modes:** A noncritical dependency prevents a critical action; timeout triggers retry while the original call is still running.
- **Validation strategy:** Measure per-hop tail latency and failure contribution; fail each dependency and verify the request preserves its invariant with documented degradation.
- **References:** [Google SRE, Handling Overload](https://sre.google/sre-book/handling-overload/); [AWS timeouts, retries, and jitter](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/).

## Lock without fencing

**Tags:** lease, stale owner, shared resource

- **Problem resolved:** Uses a distributed lock as proof that only one process can ever write.
- **Context:** The resource is separate from the lock service and a lease may expire while a client is paused.
- **Preconditions:** The protected storage does not verify ownership generation on each write.
- **Guarantees offered:** The lock service may serialize grant decisions according to its own contract.
- **Guarantees not offered:** A former owner has stopped; delayed writes are rejected; downstream side effects are exclusive.
- **Fault model:** Process pause, clock error, lease expiration, delayed request, failover.
- **Trade-offs:** Apparent simplicity hides a stale-owner race at the resource boundary.
- **Operational cost:** Corrupted state, duplicate jobs, hard-to-reproduce race investigation.
- **Simpler alternatives:** Local transaction/compare-and-set, partition ownership, or lock plus resource-enforced monotonic fencing token.
- **Implementation example:** Worker A checks its lease, pauses; worker B acquires and writes; A resumes and overwrites B's state.
- **Known failure modes:** Check-then-write race, token not checked atomically, one path omits token, token resets after restore.
- **Validation strategy:** Pause the old holder after acquisition, expire and reacquire, issue writes in both orders, and assert resource rejects stale generation.
- **References:** [Kleppmann on distributed locks](https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html); [etcd API guarantees](https://etcd.io/docs/v3.6/learning/api_guarantees/).

## Queue without backpressure or retention

**Tags:** backlog, overload, consumer lag

- **Problem resolved:** Uses a queue to absorb bursts but never limits inflow, backlog, age, or memory.
- **Context:** Producers can outpace workers for longer than the buffer can safely absorb.
- **Preconditions:** No producer pause/reject behavior, capacity limit, retention, or lag-based alert.
- **Guarantees offered:** Work may wait in the queue while storage remains available.
- **Guarantees not offered:** Bounded latency, bounded cost, or eventual processing if arrival rate stays above service rate.
- **Fault model:** Consumer degradation/outage, poison message, retry amplification, storage saturation.
- **Trade-offs:** Buffers short bursts but can turn overload into stale work and delayed failure.
- **Operational cost:** Growing storage, late events, replay pressure, recovery backlog competing with live traffic.
- **Simpler alternatives:** Bound queue and in-flight work; propagate backpressure; shed low-priority load; scale only after measuring service capacity.
- **Implementation example:** Arrival rate is 1200 messages/s; workers drain 900/s; backlog grows by about 300/s until retention or storage fails.
- **Known failure modes:** Poison message cycles; consumer prefetch exhausts memory; dead-letter replay recreates the peak.
- **Validation strategy:** Inject a producer surge and consumer slowdown; verify queue-age alerts, producer throttling, bounded storage, recovery rate above ongoing arrival, and safe DLQ handling.
- **References:** [Google SRE, Handling Overload](https://sre.google/sre-book/handling-overload/); [RabbitMQ consumer prefetch](https://www.rabbitmq.com/docs/consumer-prefetch).

## Premature distribution

**Tags:** overengineering, sharding, service split

- **Problem resolved:** Adds replicas, queues, sharding, or microservices for hypothetical growth or fashion.
- **Context:** No measured bottleneck, scale target, isolation need, or availability requirement justifies the added failure modes.
- **Preconditions:** Proposed complexity is not tied to an invariant or an observed constraint.
- **Guarantees offered:** More components and possible scaling paths.
- **Guarantees not offered:** Better correctness, lower cost, higher availability, or useful scale.
- **Fault model:** Every new network boundary introduces delay, partial failure, version skew, and operational ownership.
- **Trade-offs:** Future option value may be outweighed by immediate coordination and maintenance cost.
- **Operational cost:** More infrastructure, dashboards, deployments, paging, data migrations, and recovery procedures.
- **Simpler alternatives:** Modular monolith, single database transaction, measured vertical scaling, or explicit load test to establish a bottleneck.
- **Implementation example:** A small CRUD service adds a broker, three services, cache invalidation, and sharding without traffic evidence.
- **Known failure modes:** Distributed monolith, premature dual writes, speculative capacity, team spends time operating unused mechanisms.
- **Validation strategy:** Require a workload model and threshold at which the centralized design fails; compare alternatives using measured performance and failure recovery.
- **References:** [DDIA, 2nd edition](https://www.oreilly.com/library/view/designing-data-intensive/9781098119058/); [van Steen and Tanenbaum, Distributed Systems](https://www.distributed-systems.net/index.php/books/ds4/).
