-- Read-only vacuum, freeze-age, and dead-tuple estimate snapshot for supported PostgreSQL 15-19.
-- Run with psql -X -v ON_ERROR_STOP=1 --dbname "$DATABASE_URL" --file vacuum-analysis.sql
-- Requires catalog/statistics visibility; no extension required.
-- Cost: catalog/statistics reads and active vacuum progress inspection.
-- n_dead_tup is an estimate; last_* fields are not a complete maintenance history.
-- Progress output uses columns common across supported versions; other view columns vary by release.
-- Never run maintenance commands by appending them to this diagnostic script.
\pset pager off
\set ON_ERROR_STOP on
BEGIN READ ONLY;

\echo === Database freeze age and configured threshold ===
SELECT d.datname,
       age(d.datfrozenxid) AS xid_age_estimate,
       current_setting('autovacuum_freeze_max_age')::bigint AS autovacuum_freeze_max_age,
       round(100.0 * age(d.datfrozenxid)::numeric /
             NULLIF(current_setting('autovacuum_freeze_max_age')::numeric, 0), 2)
         AS percent_of_configured_threshold,
       d.datallowconn
FROM pg_database AS d
WHERE d.datallowconn
ORDER BY age(d.datfrozenxid) DESC;

\echo === Tables with largest estimated dead-tuple count or freeze age ===
SELECT s.schemaname,
       s.relname AS table_name,
       s.n_live_tup AS estimated_live_tuples,
       s.n_dead_tup AS estimated_dead_tuples,
       CASE WHEN c.relfrozenxid IS NULL THEN NULL ELSE age(c.relfrozenxid) END
         AS xid_age_estimate,
       s.last_vacuum,
       s.last_autovacuum,
       s.last_analyze,
       s.last_autoanalyze,
       c.reloptions AS table_storage_options,
       pg_size_pretty(pg_total_relation_size(s.relid)) AS total_size_now
FROM pg_stat_user_tables AS s
JOIN pg_class AS c ON c.oid = s.relid
ORDER BY age(c.relfrozenxid) DESC NULLS LAST, s.n_dead_tup DESC
LIMIT 100;

\echo === Active vacuum progress ===
SELECT p.pid,
       p.datname,
       p.relid::regclass AS relation_name,
       p.phase,
       p.heap_blks_total,
       p.heap_blks_scanned,
       p.heap_blks_vacuumed,
       round(100.0 * p.heap_blks_scanned / NULLIF(p.heap_blks_total, 0), 2)
         AS scan_percent,
       p.index_vacuum_count
FROM pg_stat_progress_vacuum AS p
ORDER BY p.datname, p.relid;

COMMIT;
