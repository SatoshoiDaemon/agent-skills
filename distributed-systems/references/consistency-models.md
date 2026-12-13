# Consistency models and their scope

Consistency is a contract about operations and observations. Name the object, operation boundary, ordering rule, and failure behavior. A database's transaction isolation, a broker's ordering, and an application's user-visible behavior are separate contracts.

## Common models

- **Linearizability:** every operation appears to take effect at one instant between invocation and response, and this order respects real-time precedence of non-overlapping operations. It gives a single-copy illusion for the modeled object. It says nothing by itself about multi-object atomicity, durability after a particular failure, or external side effects.
- **Serializability:** concurrent transactions have effects equivalent to some serial order. It does not necessarily preserve real-time precedence. A transaction may be serializable while an observer sees a later-started transaction before an earlier completed one.
- **Strict serializability:** serializability plus real-time order between transactions. It is stronger than serializability and is sometimes described as transaction-level linearizability.
- **Sequential consistency:** all operations appear in one total order that preserves each process's program order. Unlike linearizability, it need not preserve real-time order between processes.
- **Causal consistency:** causally related operations are observed in causal order; concurrent operations may be observed in different orders. Causality must be represented or tracked, not inferred from an untrusted wall clock.
- **Eventual consistency:** if updates stop and replicas can communicate, replicas eventually converge under the system's reconciliation rules. This promise alone sets no bound on staleness and does not guarantee monotonic reads or read-your-writes.
- **Read-your-writes:** a session sees its own successful writes in later reads. **Monotonic reads:** a session does not move backward to an older observed version. These session guarantees can improve UX without implying global linearizability.

## Stronger contracts are not “better” in every case

Stronger ordering often requires coordination, quorum communication, waiting for replicas, conflict rejection, or reduced availability during partitions. Weaker contracts can lower latency and continue accepting operations, but callers must tolerate stale state, concurrent versions, or reconciliation. The relevant choice depends on the invariant: inventory reservation and a social-feed read need not share the same contract.

Specify read and write behavior separately. For each operation state the successful acknowledgement point; whether the result is committed, replicated, durable, and visible elsewhere; what a timeout means (often unknown outcome, not rollback); whether reads can be stale and how stale; and which retry and conflict-resolution behavior is valid.

## Verification caution

History checking needs an operation model and timestamps with trustworthy real-time precedence. A checker for a register cannot establish transaction serializability for an application with multiple keys. Finite tests can find counterexamples in their histories; they cannot prove unbounded convergence or durability. See verification.md and replication.md.

References: [Herlihy and Wing, Linearizability](https://cs.brown.edu/~mph/HerlihyW90/p463-herlihy.pdf); [PostgreSQL transaction isolation](https://www.postgresql.org/docs/current/transaction-iso.html).
