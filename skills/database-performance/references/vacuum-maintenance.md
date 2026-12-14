# Vacuum, analyze, and maintenance

Maintenance protects visibility, space reuse, planner statistics, and transaction ID safety. Diagnose why maintenance is behind before running a disruptive command.

## VACUUM and autovacuum

VACUUM makes dead tuple space reusable when no active snapshot needs the versions, updates free-space/visibility information, and freezes old XIDs. ANALYZE samples rows to refresh planner statistics; it can change plans. Ordinary VACUUM usually does not shrink the relation file for the OS.

Autovacuum thresholds combine a base threshold and scale-factor behavior, with per-table overrides. High-churn small tables can benefit from lower table-specific thresholds; applying aggressive settings to every table can consume I/O/CPU and disrupt other work. Check that autovacuum is enabled, workers can access the table, worker capacity/cost limits are reasonable, and maintenance can keep up with write rate.

Inspect pg_stat_user_tables estimates and timestamps, autovacuum logs/progress, per-table reloptions, pg_stat_activity, long-running snapshots, replication slots, and freeze age. n_dead_tup is an estimate, not an exact count. A long transaction or replication horizon may prevent cleanup regardless of worker tuning.

## Visibility and index-only scans

Vacuum marks pages all-visible/all-frozen when safe. Index-only scans can avoid heap reads only when the query columns are covered and visibility-map bits allow it. High heap fetches can reflect update churn or infrequent vacuum. Do not add INCLUDE columns until index-only potential is measured.

## VACUUM FULL, FREEZE, and REINDEX

VACUUM FULL rewrites and compacts a table, requires strong locking and extra disk, and is not routine maintenance. Use only after measuring the space problem, scheduling an outage/lock impact, and having disk/recovery headroom. PostgreSQL 19 introduces REPACK as the replacement spelling for VACUUM FULL and CLUSTER, with a CONCURRENTLY mode for most of the operation. Concurrent repacking still needs a final ACCESS EXCLUSIVE swap and can wait for locks; it consumes extra space, WAL, and I/O. Verify exact semantics and target-version/provider availability before relying on it.

VACUUM FREEZE is generally part of normal freeze management; manual aggressive freezing can cause large I/O/WAL. Transaction ID wraparound prevention is urgent. Track age(datfrozenxid), per-table age(relfrozenxid), configured autovacuum_freeze_max_age, oldest snapshots, prepared transactions, slots, and worker progress. Do not suppress warnings or turn off autovacuum.

REINDEX can reclaim index bloat or repair corruption; it consumes disk, WAL, CPU/I/O and can block. REINDEX CONCURRENTLY reduces blocking at increased complexity/resource cost and is not valid in all transaction/version contexts. Check provider support, dependencies, and resulting validity.

## Statistics

ANALYZE updates estimated distributions, not exact row counts. Increase statistics target or create extended statistics only for a demonstrated estimate error that affects a plan. More detailed stats require analysis work and catalog storage. Consider autoanalyze thresholds for fast-changing tables.

## Diagnostic sequence

1. Determine whether the urgent concern is freeze age, cleanup backlog, stale estimates, index-only heap fetches, or physical disk.
2. Identify oldest xmin/transaction or replication slot preventing cleanup.
3. Compare write churn, vacuum/analyze timestamps, active progress and table-specific settings.
4. Check I/O/WAL budget, worker contention, and replica lag.
5. Change one table/setting or schedule one maintenance action; do not globally disable protection.
6. Observe dead tuple trend, freeze age, completion, query latency, I/O, WAL, and relation size.

## Version notes

Monitoring views evolve. PG19 adds new autovacuum scoring/monitoring behavior and parallel index vacuum controls; PG18/older do not expose all PG19 views/settings. Use current pg_stat_user_tables and progress views as a baseline, guard optional views by server version, and consult exact release notes. Managed services may expose only part of the upstream configuration surface.
