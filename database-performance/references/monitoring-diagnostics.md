# Monitoring and database diagnosis

Instrument the full application-to-database path. Use time windows and trends; PostgreSQL statistics counters are cumulative since a reset or server start and are not historical by themselves.

## Query workload

pg_stat_statements aggregates statements by query fingerprint and database/user, with calls, total/mean execution, rows, block activity, temp blocks, and WAL fields depending on extension/server version. It must be loaded through shared_preload_libraries and created in each database; managed services may require a setting/restart or may restrict it. Enabling planning tracking adds overhead. Capture reset time and normalize by calls or elapsed window. High total time indicates aggregate workload cost; high mean time can hide tail latency and call frequency.

Slow-query logs show individual events but can be noisy and expose statement text. Configure thresholds and sampling deliberately. auto_explain can capture plans for slow statements; ANALYZE/buffer logging adds overhead, and query text/parameters may be sensitive. Test overhead and redact.

## Sessions, waits, and locks

pg_stat_activity is a live snapshot of sessions, state, query start, transaction start, and wait events. pg_locks and pg_blocking_pids identify lock relationships. Query text may be truncated or hidden without privileges; use pg_monitor/pg_read_all_stats according to least privilege. Idle-in-transaction sessions can hold locks and old snapshots without active CPU.

Wait event type helps separate lock, I/O, client, WAL, IPC, and extension waits. A wait is a clue rather than a full causal explanation. Correlate it to SQL fingerprint, duration, and app trace.

## Tables, indexes, and I/O

pg_stat_user_tables provides estimates and scan/update counters, dead tuple estimates, and last maintenance timestamps. pg_stat_user_indexes reports scans/tuples; pg_statio_user_tables and related views provide buffer activity. Statistics resets, standby behavior, and missing query windows limit interpretation.

pg_stat_io was introduced in PostgreSQL 16 and reports I/O activity by backend/object/context; exact columns evolve. PostgreSQL 19 adds pg_stat_lock and pg_stat_autovacuum_scores, plus pg_stat_progress_repack for REPACK/CLUSTER/VACUUM FULL. These are unavailable on older majors and should be guarded by version. Combine stats with OS/provider latency and EXPLAIN BUFFERS. pg_stat_database cache hit ratios are not an SLO and can mislead across mixed workloads or resets.

## Replication, WAL, and capacity

Track WAL generation, archiver health, replication write/flush/replay LSNs, slot retention, replay lag, database/table/index size, connections, transaction rate, temp bytes, and checkpoints. Use byte/LSN distance for replay status; timestamp lag may look high while the primary is idle or low despite a backlog. A replication slot can retain WAL until disk is exhausted.

At application level, trace request ID to query fingerprint; record pool acquisition separately from execution and result handling. Report p50/p95/p99 and error rate, not only average. Avoid high-cardinality labels containing tenant IDs or raw SQL.

## Interpretation rules

- A buffer hit ratio does not prove latency is low or that storage is healthy.
- Dead-tuple and live-row counts are estimates.
- Current size is not growth; store dated samples to calculate growth.
- Index scans can reset and do not prove an index is disposable.
- Query logs/statistics may omit parameter values, planning, replicas, or queries not captured in the current window.
- Privileges, extensions, managed-service versions, and resets change what is visible.

## Production collection sequence

1. Capture version, time window, stats reset, app/service version, and traffic context.
2. Check connection/pool queues, active waits, oldest transactions, and error rates.
3. Rank normalized workload fingerprints by total and tail cost.
4. Inspect one representative plan and relevant table/index/maintenance evidence.
5. Correlate DB findings with app traces and host/provider CPU, memory, and I/O.
6. Reduce sampling/plan capture if the diagnostic load or data exposure is unsafe.
