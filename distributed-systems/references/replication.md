# Replication and durability

Replication stores copies of state across processes or failure domains. It can improve fault tolerance, locality, and read capacity, but it adds lag, coordination, repair, reconfiguration, and ambiguous outcomes. A replica count is not a durability guarantee until the acknowledgement and failure domains are defined.

## Common arrangements

- **Leader–follower:** one authority orders writes and followers apply them. It simplifies conflict handling, but failover must identify an up-to-date leader and fence the old one. Reads from followers may be stale.
- **Multi-leader:** multiple sites accept writes. It can support local writes across partitions, but concurrent updates require conflict detection and domain-specific merging; failover does not erase conflicts.
- **Leaderless/quorum:** clients or coordinators contact replica sets and apply versioning, quorum, and repair rules. Quorums can trade latency and availability for stronger overlap, but their semantics depend on membership, failure domain, version ordering, and whether the operation is read or write.

For a fixed replica set of size N, read size R, and write size W, R + W > N guarantees a set intersection in the simple majority model. That intersection alone does **not** imply linearizability: reads must select a sufficiently fresh version, concurrent writes must be ordered or merged safely, the acknowledgement must mean what callers assume, and reconfiguration must preserve overlap. Sloppy quorums, hinted handoff, dynamic membership, and heterogeneous replicas change the calculation.

## Synchronous and asynchronous replication

Synchronous replication waits for a specified replica or quorum acknowledgement before success. It can reduce acknowledged-data loss for the failures covered by that quorum, at the cost of latency and potentially write availability. Clarify whether “sync” means written to memory, flushed to durable storage, or acknowledged by a remote failure domain.

Asynchronous replication acknowledges before all copies catch up. It can reduce write latency and preserve progress through some replica outages, but promotion of a lagging replica can lose writes already acknowledged to callers. Measure replication lag and define maximum acceptable loss by failure type.

Durability depends on write-ahead logs, flush policy, replica placement, quorum configuration, backup, restore, and failover selection. Replication is not a backup; deletion, corruption, or bad writes can replicate.

## Lag, repair, and conflicts

**Replication lag** is delay between commit and replica visibility. Expose lag as age or log position; do not infer freshness from a replica's “healthy” status. **Read repair** repairs divergence during reads; it can leave cold keys stale. **Anti-entropy** compares replicas in the background, often using checksums or Merkle trees, but needs bounded resource use and conflict semantics.

Version vectors, logical versions, or causal metadata can identify concurrent versions. Resolution rules include domain merge, user resolution, rejection, or deterministic last-writer-wins. A deterministic winner may converge while discarding user data.

## CRDTs

Convergent state-based CRDTs rely on a join-semilattice and monotonic merge; operation-based CRDTs rely on commutativity and delivery assumptions. Under their mathematical conditions, replicas can merge without coordination and converge after updates propagate. The data type is the guarantee: many CRDTs cannot naturally express “exactly one owner,” bounded inventory, a unique username, or a cross-object transaction. Metadata growth, tombstone retention, duplicate/noncausal delivery, and application semantics remain operational concerns.

## Validation

Test stale reads, lagging replicas, quorum loss, concurrent writes, promotion after acknowledged writes, duplicate repair, and recovery after replica rebuild. Verify durable state after process and host crashes at the documented acknowledgement boundary. Compare the exact product/version configuration to its official contract.
