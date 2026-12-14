# PostgreSQL internals that affect application performance

This guide connects storage and execution mechanisms to evidence an application engineer can observe. Confirm exact major version: catalog columns, statistics views, defaults, and new features evolve.

## Heap, pages, tuples, and visibility

PostgreSQL's ordinary table storage is a heap: rows are not physically ordered by a primary key. Relation files are divided into fixed-size pages (commonly 8 KiB, unless built with a different BLCKSZ). A heap tuple includes transaction visibility metadata and a row identifier. An UPDATE normally creates a new tuple version; DELETE marks the old version dead rather than immediately removing it.

An MVCC snapshot decides which tuple versions are visible to a statement or transaction. Readers generally do not block writers, but old snapshots can prevent VACUUM from reclaiming versions still potentially visible. Long transactions, idle-in-transaction sessions, replication slots, and prepared transactions may hold back cleanup/freeze horizons. Diagnose the oldest relevant transaction/snapshot, not just the number of dead tuples.

Heap pages use line pointers and free space. Repeated updates/deletes can leave reusable space inside a relation without returning that space to the filesystem. Table bloat and index bloat are different; raw relation size alone does not prove wasted space. Compare churn, free space, index structure, and trustworthy bloat estimates before rebuilding.

## HOT updates and index write cost

Heap-Only Tuple updates can avoid new index entries when indexed values are unchanged and the replacement tuple fits on the same page. This reduces index churn and WAL. It is less likely when frequently updated columns are indexed, the page is full, or a changed column participates in an index. Lower fillfactor can leave room for updates but increases table size and cache/I/O demand. Summarizing indexes such as BRIN have different maintenance behavior. Confirm HOT/update statistics on the target release rather than assuming every update rewrites every index.

Each additional index can increase INSERT/DELETE work, WAL, vacuum work, cache pressure, and backup size. Indexing a frequently updated column can prevent HOT updates even if the index looks small.

## TOAST

Variable-length values that cannot fit efficiently in a heap tuple may be compressed and/or stored out-of-line in a TOAST relation, with references retained in the heap row. This supports wide TEXT, JSONB, arrays, and bytea values without making every heap page enormous. Fetching a wide toasted value adds TOAST/index I/O and transfer cost; selecting it unnecessarily can turn a narrow lookup into large work. Monitor the associated TOAST relation and avoid full document payloads in list endpoints.

Compression defaults and available algorithms depend on version/build. PostgreSQL 19 release notes change the default TOAST compression to LZ4; do not assume that default for older versions or provider builds.

## Visibility map, free space map, and VACUUM

The visibility map records pages known all-visible (and all-frozen). It lets an index-only scan skip heap visits when the required columns are in the index and visibility information is valid. Frequent updates clear visibility bits; vacuum restores them after old versions are removable. If EXPLAIN shows many heap fetches on an intended index-only scan, check churn and vacuum progress.

The free space map summarizes reusable page space for future tuple placement. It does not mean that space has been returned to the OS. VACUUM cleans dead tuples when safe, updates visibility/free-space metadata, and supports freezing; ordinary VACUUM generally makes space reusable within the relation. VACUUM FULL rewrites the relation and needs strong locking and extra disk. Newer PostgreSQL releases add other rewrite/repack options; use their version-specific documentation.

## WAL, commit, and checkpoints

Write-ahead logging records changes before corresponding data pages can be considered durable. A commit normally waits for the configured durability behavior, often WAL flush, not for every changed heap/index page to be written. WAL also supports crash recovery, replication, archiving, and point-in-time recovery.

Checkpoints flush dirty buffers and bound recovery work. Too-frequent checkpoints can increase full-page images/WAL and I/O bursts; too-infrequent checkpoints need more WAL/disk and recovery time. Inspect WAL rate, checkpoint timing, storage latency, and replica/archiver behavior before tuning. Avoid weakening durability settings as a routine latency fix.

## Buffer cache and I/O

Shared buffers are PostgreSQL's buffer cache; the OS page cache also caches relation/WAL files. A PostgreSQL buffer hit means the requested block was in shared buffers, while a read can still be served from OS cache. A high shared hit ratio is not proof of good latency, and ratios are especially misleading without a defined interval and workload. Use pg_stat_io where the version exposes it, OS/provider I/O metrics, EXPLAIN BUFFERS, and latency together.

## Planner, estimates, and cost model

The planner enumerates candidate plans and estimates rows and cost using statistics, constraints, operator metadata, and configuration. The executor then runs the chosen plan tree, requesting and passing tuples between scan, join, filter, sort, and aggregate nodes. Cost units are relative estimates, not milliseconds. A wrong cardinality estimate can change join order, scan type, hash size, sort, and parallel choice. Common causes include stale statistics, skew, correlated columns, parameter-specific values, expressions/casts, and RLS/security context.

ANALYZE samples data. Extended statistics can represent cross-column dependencies, most-common-value combinations, or distinct-count relationships when single-column statistics are insufficient. Statistics targets trade analyze time/catalog size for estimate detail. Test with the real query parameters and role; global plan hints or forced join types can hide the actual issue.

Prepared statements may use custom or generic plans. Generic reuse saves planning work but can be poor for skewed values. The server, driver, proxy, prepare threshold, and statement lifetime affect whether this appears in production. Compare plans across common and rare parameter classes.

## Parallel execution and JIT

Parallel scans/joins/aggregates can reduce wall time for sufficiently large CPU-bound work, but workers consume CPU, memory, and I/O and may be unavailable under global worker limits. Small queries can lose to setup/coordination overhead. Check planned vs launched workers and concurrent workload.

LLVM JIT can reduce expression evaluation cost in expensive CPU-bound queries, but compilation adds startup cost. It often does not help short OLTP statements. Compare planning, JIT generation, and execution time; adjust thresholds only with representative evidence.

## Temporary files, memory, and spill

Sorts, hashes, materialization, and some aggregates may spill to temporary files when their memory needs exceed available work_mem. A temp spill is a clue, not automatically a reason to raise work_mem. work_mem applies per memory-consuming plan node and can multiply across simultaneous sessions and parallel workers. Bound concurrency and estimate aggregate worst-case memory before increasing it. EXPLAIN ANALYZE output, temp-file logs, pg_stat_statements temp blocks, and I/O metrics can identify spill pressure.

## Transaction ID wraparound

XIDs are finite; PostgreSQL freezes old tuple XIDs so visibility comparisons remain safe. Approaching wraparound is a correctness/availability emergency, not ordinary bloat. Track age(datfrozenxid), per-table freeze age, autovacuum progress, oldest snapshots/slots, and logs. Do not disable autovacuum or run disruptive maintenance without recovery planning.

## Diagnostic mapping

| Symptom | Inspect |
|---|---|
| Index-only scan still reads heap | Visibility map/vacuum, heap fetches, update churn |
| UPDATE-heavy table and large indexes | HOT ratio, indexed changed columns, fillfactor, index count |
| Sudden temp I/O | Plan sort/hash nodes, work_mem × nodes/workers/sessions, concurrency |
| Estimate mismatch | Stats freshness, skew/correlation, extended stats, parameters, role/RLS |
| WAL/replica lag spikes | Write volume, checkpoints/full-page images, batch size, durability/replication path |
| Disk grows but rows do not | Dead versions, index/TOAST growth, retention, reusable vs reclaimable space |
| Freeze warnings | XID age and oldest xmin holders; treat as urgent operations work |
