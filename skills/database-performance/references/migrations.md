# Safe migrations and schema evolution

Treat migration SQL as production code. Review the exact database/version, operation order, lock behavior, rewrite risk, WAL/replication cost, available disk, app rollout, and recovery path. PostgreSQL DDL lock modes and rewrite behavior vary by statement and release; use the versioned command reference rather than a blanket “online” label.

## Expand, migrate, contract

For an incompatible logical change, use staged compatibility:

1. **Expand:** add nullable/new structures that old and new code tolerate; build needed indexes safely.
2. **Deploy compatible code:** dual-write or read fallback while old/new app instances overlap.
3. **Backfill:** update bounded key ranges in resumable, idempotent batches.
4. **Validate:** reconcile counts/invariants, add or validate constraints, and observe replica lag.
5. **Switch:** use the new representation and stop old writes.
6. **Contract:** remove old structures in a later release after all readers/writers are retired.

Renaming a column in one migration is not automatically compatible with a rolling deploy. Prefer add/copy/switch/drop.

## Lock and rewrite review

For each statement, record:

- Lock mode and whether writes/reads block; include lock queue risk and timeout.
- Table/index scan duration and whether it rewrites heap/index files.
- WAL generated, disk headroom, replica/backup/archive effects, and crash recovery.
- Whether a transaction wrapper makes an online operation invalid.
- Progress view/log signal, expected duration range, stop condition, and resume/recovery method.

Examples requiring explicit review include adding constraints/defaults on populated tables, type changes, SET NOT NULL, foreign keys, unique constraints, reindexing, and dropping columns. Defaults and fast-path behavior changed across PostgreSQL releases; never generalize from another major.

## Online indexes and constraints

CREATE INDEX CONCURRENTLY avoids a long write-blocking lock for much of the build but scans multiple times, waits for transactions, consumes resources, cannot run inside a transaction block, and may leave an invalid index after failure. Inspect pg_index.indisvalid and clean up/retry deliberately.

For supported constraints, adding NOT VALID can avoid validating existing rows during initial lock acquisition; VALIDATE CONSTRAINT scans existing rows later under a less restrictive lock while new changes are enforced. Check constraint kind, engine version, migration runner transaction behavior, and Prisma migration execution details. A unique constraint may need a concurrently built unique index attached with a separate DDL step where supported.

## Backfills and large data changes

Do not perform an unbounded rewrite/backfill in a deployment transaction. Use indexed stable key ranges, bounded batches, idempotent updates, checkpointed progress, rate limits, and a pause/restart control. Avoid OFFSET for deep batches. Monitor locks, WAL rate, replica lag, dead tuples, vacuum, table bloat, and application p95/p99.

Large deletes also create dead tuples and WAL; retention by partition detach/drop can be operationally efficient when the schema and query semantics already fit partitioning. Do not introduce partitioning solely for a one-time deletion without a broader case.

## Prisma Migrate

Prisma Migrate creates an editable SQL history from the Prisma schema and allows custom SQL for native features. Inspect every production migration SQL file. Use the documented deployment flow, not development commands such as migrate dev/reset, in production. Keep migration history immutable after application; resolve failures intentionally and understand drift before marking a migration applied or rolled back.

Features outside the Prisma schema—such as some expression/concurrent indexes, RLS policies, triggers, functions, or views—may need hand-written migration SQL. Ensure future introspection and schema changes do not silently remove or contradict them. Verify exact Prisma version support: Prisma 7 and Prisma 8 RC use substantially different upgrade/migration models.

Separate runtime pooled connection from direct migration connection where the pooler/feature requires it. Migrations may need session state, DDL locks, or longer statements. Never expose real URLs in logs or artifacts.

## Rollback and recovery

Database rollback is not always possible after data loss, destructive DDL, or irreversible transformation. Prefer forward-fix for compatible additive changes; define restore/PITR and reconciliation paths before irreversible work. Retain old columns/data until the new path is verified. A migration marked failed may have partially applied statements depending on transaction semantics; inspect actual schema and data before rerunning.

## Review checklist

- Compatibility of old/new application versions during rollout.
- Exact generated/custom SQL and server version.
- Lock timeout, statement timeout, and lock acquisition.
- Rewrite, scan, WAL, disk, and replica impact.
- Online operation transaction constraints.
- Backfill batching, idempotency, progress, and throttling.
- Validation and constraint enforcement.
- Monitoring, stop/continue criteria, and recovery.
- Migration history, drift, and ORM representation.
