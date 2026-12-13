# Transactions, locking, and concurrency

Start from the invariant the operation must preserve. Choose transaction boundaries and isolation to make that invariant true under concurrent requests, jobs, retries, and crashes.

## Isolation and anomalies

- **Read Committed** gives each statement a fresh snapshot in PostgreSQL. Two reads in one transaction can observe different committed states.
- **Repeatable Read** uses a stable snapshot for the transaction in PostgreSQL, but can still permit serialization anomalies such as write skew.
- **Serializable** detects dangerous dependency patterns and aborts a transaction when needed; callers must handle serialization failures safely.

Isolation names are not identical across engines. Verify the actual connector/version behavior. ACID is not a substitute for defining business invariants.

Lost updates occur when concurrent read/modify/write sequences overwrite each other. Use an atomic guarded UPDATE, a version column/optimistic compare-and-swap, or a row lock as appropriate. Write skew occurs when transactions make individually valid writes based on a shared predicate and jointly violate an invariant; a unique/check/exclusion constraint or stronger isolation may be required.

Example guarded debit:

~~~sql
UPDATE account
SET balance = balance - $2
WHERE id = $1 AND balance >= $2
RETURNING balance;
~~~

Check affected rows and enforce account identity/tenant scope. Atomic counters can use an in-place increment, but a single hot row can serialize throughput; partitioned counters or aggregation may be needed only after measurement.

## Locks and deadlocks

PostgreSQL uses table-level locks for DDL and relation operations and row-level locks for conflicting row changes. A SELECT normally does not block a writer, but SELECT FOR UPDATE/SHARE acquires row locks and can wait. Locks can be held until transaction end; transaction duration matters.

Deadlocks form a cycle of lock dependencies. PostgreSQL aborts a participant, but repeated deadlocks indicate a lock-order or transaction design problem. Acquire resources in a consistent order, keep transactions short, index update predicates, and avoid external network calls while holding locks. Use pg_blocking_pids, pg_locks, wait events, deadlock logs, and transaction start times to reconstruct the graph.

FOR UPDATE is useful when a read/modify/write must serialize on selected rows. It narrows concurrency and should be scoped to the exact rows. NOWAIT turns waiting into an immediate error; SKIP LOCKED intentionally skips locked rows and suits work claiming, but can starve rows or change user-visible ordering.

Advisory locks are application-defined, not automatically tied to row integrity. Define stable key derivation, lock scope (session vs transaction), ownership, timeout, and collision behavior. Session locks are dangerous through transaction-pooling proxies.

## Queue processing

A PostgreSQL-backed queue can atomically claim a batch:

~~~sql
WITH claimed AS (
  SELECT id FROM job
  WHERE status = 'ready' AND run_at <= now()
  ORDER BY run_at, id
  FOR UPDATE SKIP LOCKED
  LIMIT $1
)
UPDATE job AS j
SET status = 'running', claimed_at = now()
FROM claimed
WHERE j.id = claimed.id
RETURNING j.id, j.payload;
~~~

Support the filter/order with a suitable index, possibly a partial index, and keep claim/update atomic. Add lease expiry/recovery for workers that crash after claim. Do not hold the DB transaction open while processing a job. Make handlers idempotent because delivery may repeat.

## Retries and idempotency

Retry only known transient failures such as serialization failures or selected deadlock/connection events. Bound attempts, use exponential backoff with jitter, expose retry metrics, and respect request/job deadlines. Never retry a non-idempotent external effect blindly.

Use idempotency keys with a database uniqueness constraint and store the committed outcome atomically. For external publication, use a transactional outbox or another durable handoff: commit the business change and outbox row together, then publish asynchronously with deduplication.

## Prisma transactions

Prisma nested writes, sequential transaction arrays, and interactive transactions serve different cases. Sequential transactions are appropriate when query results do not determine later operations. Interactive transactions support read/modify/write but keep callback work short and database-only. Configure isolation only after identifying the invariant and connector behavior. Catch and retry only known transient codes with idempotent logic. A transaction timeout does not make external side effects atomic.

## Diagnosis and review

For a concurrency incident, collect blocked and blocking sessions, wait events, transaction duration, SQL fingerprint, lock order, and isolation. Reproduce with at least two concurrent actors and failure/retry paths. Validate invariant preservation, deadlock/wait rate, throughput, tail latency, and starvation under load.
