# Coordination, failure detectors, and ownership

## Failure detectors are suspicions

In an asynchronous system, a timeout cannot distinguish a crashed process from a delayed one. A failure detector trades false suspicions against detection delay. Heartbeats and gossip disseminate observations, but neither establishes exclusive ownership or safe commit order by itself. Ask what behavior follows a false positive.

Gossip can spread membership, health, and approximate state with scalable fan-out and eventual convergence under connectivity assumptions. It can carry stale or conflicting observations, consume bandwidth, and delay convergence during partitions. Pair it with a merge rule and a stronger authority for decisions that need uniqueness.

## Locks and leases

A distributed lock coordinates clients through a remote authority. The lock service may serialize acquisition, but a process can pause after acquisition, lose its lease, resume, and issue a delayed write after another owner has taken over. Checking expiry in the old client is not sufficient: it may pause after the check. Lease safety depends on clock and renewal assumptions; a timeout does not kill the old owner.

For correctness-sensitive writes, issue a monotonically increasing **fencing token** on acquisition and require the protected resource to atomically reject tokens older than the newest accepted token. Every write path must enforce the check. If a resource cannot compare tokens, the lock may only be an efficiency hint, not a proof of exclusive effects.

Do not use a distributed lock to replace a transaction over a local invariant. If one database transaction, unique constraint, compare-and-set, or partition owner can enforce the invariant, prefer it. A lock may coordinate who attempts a change while the storage operation still needs atomic validation.

## Coordinate less when semantics permit

Coordination-free designs can assign ownership by partition, use commutative operations, append immutable events, accept concurrent versions for later merge, or make consumers idempotent. These moves trade immediate global decisions for explicit ownership and reconciliation. Confirm that the business rule is actually mergeable.

Review the coordinator's availability and blast radius. A singleton scheduler or lock server is itself a dependency and may need replicated state, fencing, timeouts, and recovery. Avoid a chain in which every request synchronously coordinates with several services.

References: [Chandra and Toueg, Unreliable Failure Detectors](https://www.cs.utexas.edu/~lorenzo/corsi/cs380d/papers/ChandraToueg.pdf); [etcd API guarantees](https://etcd.io/docs/v3.6/learning/api_guarantees/); [Kleppmann, distributed locks and fencing](https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html).
