# Partitioning, replicas, and horizontal scale

Scaling changes consistency and operations as well as throughput. First prove the limiting resource and verify that SQL, indexes, model, and concurrency are already reasonable.

## Partitioning

PostgreSQL declarative partitioning divides a logical parent into range, list, or hash partitions. It is most useful when queries constrain the partition key so pruning removes most partitions, or when retention/maintenance can detach or drop old ranges efficiently.

Design steps:

1. Derive a candidate key from real filters, retention, write distribution, and uniqueness requirements.
2. Check that the common query predicates allow pruning, including parameterized plans and prepared statements.
3. Use EXPLAIN to verify partitions scanned/pruned on representative values.
4. Estimate partition count, planning/catalog overhead, per-partition indexes, and operational automation.
5. Test inserts at boundaries, late data, unique/foreign-key requirements, and attach/detach migrations.

PostgreSQL uniqueness constraints on a partitioned table generally need to include the partition key; verify exact-version behavior. Native partitioning does not provide a general global index across partitions. Too many tiny partitions increase planning and maintenance overhead. Partitioning is not a generic substitute for a selective index, and may increase complexity without speeding queries that touch most partitions.

## Read replicas and consistency

Physical streaming replicas replay WAL and can scale eligible reads, provide recovery options, or support isolated analytics. They are generally read-only and asynchronous replicas can lag. Logical replication has different filtering/schema/apply semantics; validate the use case and version.

Read/write splitting needs an explicit consistency contract. Read-after-write requests may need to stay on the primary, use a sticky-primary window, or wait until a replica has replayed a known commit LSN. A timestamp-based replay-lag metric can mislead when the primary is idle; compare LSN positions and application-visible guarantees.

PostgreSQL 19 adds WAIT for a standby to wait until an LSN is written, flushed, or replayed, which can support read-your-writes flows. Check release/provider availability and include the wait in the request latency/error budget before using it.

Replica conflicts, long-running reports, WAL retention, replication slots, failover, and connection limits are operational concerns. Do not send transactional reads to a replica merely because it exists. Test behavior during lag, promotion, and network failure.

## Sharding

Sharding distributes data ownership and load across independent databases, but adds routing, cross-shard query/transaction limits, resharding, hotspots, global uniqueness, migration, observability, and recovery complexity. Consider it only after measuring that vertical scaling, query/index work, workload isolation, partitioning, and read replicas cannot meet requirements.

Choose shard keys from access locality, tenant skew, growth, and rebalancing requirements. Avoid a key that creates a hot shard. Define cross-shard operations and failure behavior before adoption.

## Capacity progression

Use evidence to choose the smallest architectural step:

- Reduce wasted SQL/round trips and bound results/concurrency.
- Right-size CPU, memory, storage, and connection pools.
- Separate heavy reporting/batch work or use refreshable materialized results.
- Add read replicas for eligible read traffic with accepted lag semantics.
- Partition for lifecycle/pruning needs.
- Shard when a single node is a demonstrated capacity or isolation boundary and the product can own the distributed costs.

Validate with mixed load, failover, lag, maintenance, and deployment scenarios—not peak throughput alone.
