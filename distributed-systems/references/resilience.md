# Resilience and recovery

## Deadlines, timeouts, and cancellation

A **timeout** bounds one wait. A **deadline** bounds the whole operation. Propagate the remaining budget downstream and stop work after cancellation where safe; resetting a fresh timeout at every hop can multiply total latency. Distinguish caller cancellation from a request that may already have committed: a timeout often leaves the result unknown.

Set budgets from measured tail latency, dependency behavior, and the caller's SLO. Account for connection establishment, DNS, TLS, queueing, retries, and shutdown. A timeout that is too short creates duplicate load; one that is too long ties up finite workers and connections.

## Retries without amplification

Retry only transient failures, within one well-defined layer, with an idempotent operation or a deduplication contract. Use exponential backoff with a cap and randomized jitter to spread clients. A retry budget limits extra attempts relative to original traffic or a time window. Propagate one deadline and stop when the remaining budget cannot cover another attempt.

Retries multiply across layers: if each of k layers makes r attempts, the worst-case downstream calls can approach r^k. During an outage, retries can exhaust threads, connections, queue capacity, or provider quotas and keep the dependency unavailable. Use an explicit policy for each error class and expose retry counts.

## Bulkheads, breakers, and overload

- **Bulkheads** isolate resource pools or concurrency limits so one dependency or tenant cannot consume all capacity.
- **Circuit breakers** temporarily stop calls after evidence of failure, then permit bounded probes. They need state transitions, thresholds, recovery behavior, and careful handling of shared versus per-process state.
- **Load shedding** rejects or degrades work before queues and resource pools saturate.
- **Graceful degradation** preserves a lower-cost useful response while clearly labeling stale or partial data.
- **Backpressure** slows or refuses upstream work based on downstream capacity.

These mechanisms do not repair incorrect state. They control resource use and failure propagation. A thundering herd can return when a breaker closes or a shared cache expires; jitter, admission control, and gradual ramp-up help.

## Shutdown and disaster recovery

On graceful shutdown, stop accepting work, stop claiming new messages, drain within a deadline, persist checkpoints, release or expire claims safely, then close dependencies. If the drain deadline expires, leave work recoverable and make side effects idempotent.

Define **RPO** (maximum data loss measured in time or records) and **RTO** (target time to restore service) per failure domain. A backup is useful only if restore time, credentials, dependencies, data integrity, and failover/failback procedures are tested. Replication can spread corruption; backups and isolated restore drills address different risks.
