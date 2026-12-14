# Partitioning, placement, and capacity

Sharding divides a logical dataset or work stream among partitions. It can spread storage, writes, and parallel work, but adds routing, rebalancing, cross-partition transactions, skew, and failure recovery. State the measured bottleneck it addresses.

## Placement strategies

- **Range partitioning** places nearby ordered keys together. It supports range scans and locality, but sequential keys or uneven ranges can create hot partitions. Split points can move during active traffic.
- **Hash partitioning** spreads keys but destroys natural range locality. A key hash change or shard-count change may remap most data.
- **Consistent hashing** maps keys and nodes on a ring; adding/removing nodes typically moves a subset, depending on virtual nodes and the placement algorithm. It does not guarantee balanced load or solve hot keys.
- **Rendezvous (HRW) hashing** ranks candidate nodes per key and selects the highest score; it has useful minimal-movement properties when membership changes but still requires stable node identity and a measured key distribution.

Choose keys that align with access patterns, tenant isolation, growth, and transaction boundaries. A single popular tenant, account, or range can dominate throughput even when the key count is large. Salting can split hot writes but makes reads/aggregations fan out and may weaken per-key ordering.

## Rebalance and migration

Moving a partition during traffic needs a protocol: source of truth, copy snapshot, concurrent-write capture, cutover epoch, routing update, retry/fencing, rollback, and cleanup. Define the invariant during dual-read/write windows. Avoid unprotected dual writes to old and new stores.

Measure moved bytes and write rate, not just changed shard count. Bound migration bandwidth, isolate it from foreground traffic, monitor lag and errors, and make restart/resume idempotent. Rebalancing may create temporary load amplification or stale reads.

## Scaling and noisy neighbors

Horizontal scale helps only when work can be partitioned and coordination/serial bottlenecks do not dominate. Vertical scale may be simpler until one machine's resource limits become binding. Stateless services are easier to add/remove; stateful workers need ownership, checkpointing, and recovery.

Track throughput, saturation, queue age, per-shard skew, CPU, memory, I/O, network, and tail latency. Isolate tenants or workload classes when one noisy neighbor can consume shared limits. Project capacity from observed request mix and failure/recovery load rather than peak averages alone.
