# Performance anti-patterns

Use this table to generate hypotheses, not automatic diagnoses. Confirm the observed workload and target version before changing code or schema.

| Anti-pattern | Consequence | Evidence to collect | Safer alternative |
|---|---|---|---|
| N+1 queries | Round-trip latency and connection occupancy grow with row count | Query count/fingerprints per request; repeated SQL | Bounded set-based query, supported batching, or relation loading after measuring row duplication |
| Overfetching | More heap/TOAST reads, network bytes, serialization and memory | Selected columns, rows/bytes, response trace | Select only required fields; paginate children |
| Unbounded queries/results | Memory, locks, transfer and timeout risk | Rows returned, duration, payload size | Stable ordering, LIMIT/cursor, explicit maximum |
| Unbounded concurrency | DB saturation, queueing, tail latency and retries | Active sessions, pool waiters, CPU/I/O, request fan-out | Admission control, bounded worker pools, backpressure |
| PrismaClient per request | Repeated pool creation and connection storms | Client construction and connection count by process | One reused client/pool per long-lived process |
| Connection leaks | Pool wait, idle-in-transaction sessions, held locks | Checkout duration, transaction state, shutdown behavior | Scoped release/finally and graceful drain |
| Oversized pools | Backend memory and scheduler contention; more simultaneous SQL | Global pool budget and DB saturation | Right-size globally; use proxy/backpressure if needed |
| Long transactions | Locks, old snapshots, vacuum delay and connection occupancy | xact age, idle-in-transaction, oldest xmin | Short database-only transaction; move external work outside |
| Network calls inside transactions | Held locks/connections during variable remote latency | Trace timing and transaction duration | Commit then use outbox/async handoff |
| Missing FK indexes | Slow parent delete/update, cascade, or child lookup | FK definition and plans/lock time | Add referencing-side index when workload needs it |
| Redundant/excess indexes | Write/WAL/vacuum/cache/storage amplification | Definitions, dependencies, usage interval | Consolidate only after semantic and workload review |
| Indexing every column | Write amplification and planner choices grow | DML rate, index count/size, plans | Index actual predicates/joins/order |
| Non-sargable predicates | Index path unavailable or excess rows scanned | Predicate expression, casts, plan | Range/compatible operator or measured expression index |
| Harmful implicit casts | Index/operator mismatch or estimate error | EXPLAIN, parameter types, casts | Align parameter and column types |
| Deep OFFSET pagination | Work grows with skipped rows | Offset, plan rows, p95 by page depth | Keyset cursor with deterministic unique order |
| Application-side aggregation | Excess transfer and CPU/heap use | Rows transferred vs output | SQL aggregate/window where semantics fit |
| Synchronous giant backfill | Long locks, WAL, replica lag, dead tuples | Transaction size/duration, WAL/lag | Bounded resumable batches |
| Blocking migration | Requests queue behind DDL lock or rewrite | Lock graph, DDL plan/version | Expand/contract, concurrent build or staged validation where supported |
| Premature caching | Staleness/invalidation risk without proven benefit | Source read cost/frequency/freshness | Fix SQL/index/model first; cache only with contract |
| Premature partitioning | More planning/DDL/operations without pruning benefit | Pruning plans, data lifecycle | Partition only for measured pruning/retention/maintenance need |
| Premature sharding | Cross-shard complexity, hot spots, migration burden | Single-node capacity and workload evidence | Tune/scale simpler layers first |
| Unsafe raw SQL | Injection, authorization bypass, correctness risk | String construction and trust boundaries | Parameterize values; allow-list identifiers; review tenant/RLS scope |
| Ignoring RLS | Tenant isolation bypass or role-dependent plan errors | Runtime role, policies, pool context | Preserve RLS; test plans and isolation under real role |
| Routine VACUUM FULL | Strong locks, rewrite, extra disk/I/O | Bloat evidence and maintenance impact | Ordinary vacuum, retention, planned reindex/repack when justified |
| Disabling autovacuum | Dead tuple and wraparound risk | Freeze age, vacuum backlog | Targeted table tuning and capacity investigation |
| Evidence-free config changes | Regression, memory exhaustion, lost durability | Before/after metrics and workload | One controlled change with rollback and monitoring |
| Ignoring ORM version changes | Pool/SQL/default changes misdiagnosed | Exact packages/adapters and release notes | Compare version-specific behavior and generated SQL |
| Mean-only performance evaluation | Tail failures hidden | p50/p95/p99, errors, workload mix | Report percentiles and sustained load |
| Query-only optimization during concurrency bottleneck | Isolated query improves while queue/resource pressure worsens | Pool wait, locks, DB CPU/I/O, throughput | Diagnose end-to-end queueing and mixed workload |
| Dropping indexes from low counters | Rare, standby, constraint, or seasonal path regresses | Reset time, dependencies, plans, full workload cycle | Review manually; stage disable/drop and monitor |
