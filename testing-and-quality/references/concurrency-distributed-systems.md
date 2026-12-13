# Concurrency and distributed-systems testing

Test the guarantee at the layer that provides it. A transport may promise at-least-once delivery, a database may provide transaction isolation, and application code may provide idempotent effects. Do not attribute one layer's guarantee to the whole system or claim exactly-once processing without a precisely defined observable effect and failure model.

## Concurrency hazards

Include scenarios for race conditions, lost updates, write skew, duplicate claims, deadlocks, starvation, non-linearizable reads, message reordering, stale leases, split-brain ownership, retry storms, clock skew, partial commit and shutdown with in-flight work.

## Make races reproducible

- Use barriers, latches, controllable schedulers or instrumented hooks to pause concurrent operations at meaningful points, such as after a read and before a conditional write.
- Use separate connections/processes when validating a database or inter-process guarantee.
- Use a fake clock for TTL, lease expiry, retry backoff and scheduled jobs; advance it explicitly.
- Run multiple commands concurrently and record their invocation/response history.
- Compare the history to a sequential model or check invariants such as unique ownership, nonnegative inventory and one durable effect per idempotency key.
- Inject failure at a specific boundary: before commit, after commit but before acknowledgment, during network response, during worker shutdown.

Arbitrary sleeps are weak: they depend on scheduler load and may not reach the intended interleaving. A sleep can provide a bounded timeout around a condition, but it should not be the synchronization mechanism.

## Distributed delivery and recovery

Test at-least-once delivery by delivering an event more than once and verifying idempotent effects. Test deduplication storage and effect commit atomically where required. Test events out of order if transport does not guarantee order. For transactional outbox, verify the domain update and outbox record commit together, retries publish pending rows, and a repeated publish does not duplicate the consumer effect.

For a worker:

1. Claim a job using the real concurrency mechanism.
2. Pause or crash it at each relevant boundary.
3. Advance lease time or trigger recovery.
4. Resume a competing worker.
5. Assert one valid owner at a time, no lost work, bounded retries, and no duplicate irreversible effects.

Test fencing tokens where stale owners may resume; a lease timeout alone does not stop an old process from writing.

## Linearizability and eventual consistency

Use history-based checking when an operation claims a single atomic order. A successful concurrent history should correspond to a valid sequential history respecting real-time precedence. For eventual consistency, define what is immediately guaranteed, what can lag, the convergence condition, a bounded observation window, and whether reads may be stale. Do not use an arbitrary sleep as proof of convergence; poll a meaningful condition with a safety timeout and capture the final state.

## Limits and diagnostics

Concurrency tests explore selected schedules and do not prove safety for every schedule. Preserve failing schedules/seeds and machine/runtime details. Run repeated or randomized schedules only in controlled CI lanes and use deterministic reproductions for regressions. Keep timeouts distinct from assertions; a timeout is a failure signal, not a correct eventual result.
