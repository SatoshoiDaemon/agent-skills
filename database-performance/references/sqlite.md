# SQLite: secondary coverage

SQLite is an embedded database with a different concurrency and deployment model. Identify whether the application uses a local file, shared volume, or a compatible remote/libSQL service; filesystem semantics and adapter behavior matter.

## Query planning

Use EXPLAIN QUERY PLAN to see scans, searches, index use, covering index use, and temporary B-trees. SQLite's query planner is cost-based; a scan can be correct for small/high-match data. Composite indexes, expression indexes, partial indexes, and covering indexes are available subject to version and expression rules. Run ANALYZE or PRAGMA optimize as appropriate for the version and workload, and verify plans after data changes.

Avoid non-sargable predicates and unbounded result sets. Indexes consume file space and slow writes. Check data affinity/type behavior and collation because SQLite typing differs from rigid server databases.

## Concurrency and journaling

SQLite allows concurrent readers but only one writer at a time per database file. WAL mode can improve reader/writer coexistence, but does not enable multiple simultaneous writers; checkpointing and long readers can grow the WAL file. Keep write transactions short, configure busy timeout deliberately, and use transaction modes appropriate to contention. Do not place a hot database on an unreliable network filesystem without validating locking/durability semantics.

Connection pools should be small and adapter-specific. Prisma 7 has adapters such as better-sqlite3 and libSQL; the chosen driver has different sync/async and concurrency behavior. Do not apply PostgreSQL pool arithmetic to a local SQLite file without considering the single-writer constraint.

## Maintenance and scale

VACUUM may rewrite the database file and needs temporary free disk; it is not a routine latency fix. Backups and checkpoints can contend with writes. Define file growth, WAL, backup, retention, encryption, and restore validation.

Use a client/server database when multi-host write concurrency, centralized access control, online replicas, or operational scaling needs exceed SQLite's fit. Choose based on measured requirements, not database popularity.
