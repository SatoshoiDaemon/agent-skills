-- Read-only top pg_stat_statements entries for supported PostgreSQL 15-19 using psql.
-- Run with psql -X -v ON_ERROR_STOP=1 --dbname "$DATABASE_URL" --file slow-queries.sql
-- pg_stat_statements must be preloaded (shared_preload_libraries) and created in this database.
-- Requires permission to read the view; pg_read_all_stats or pg_monitor may be needed.
-- Displays normalized query text (truncated to 500 chars). Review/redact before sharing.
-- Cost: scans the extension's in-memory statistics view; avoid frequent polling on an incident DB.
-- Counters are cumulative since reset; mean times are not latency percentiles.
\pset pager off
\set ON_ERROR_STOP on
BEGIN READ ONLY;

SELECT CASE WHEN e.oid IS NULL THEN 'false' ELSE 'true' END AS pss_present,
       n.nspname AS pss_schema
FROM (SELECT 1) AS seed
LEFT JOIN pg_extension AS e ON e.extname = 'pg_stat_statements'
LEFT JOIN pg_namespace AS n ON n.oid = e.extnamespace
\gset

\if :pss_present
\echo === pg_stat_statements: highest cumulative execution time ===
SELECT s.queryid,
       s.calls,
       round(s.total_exec_time::numeric, 2) AS total_exec_ms,
       round(s.mean_exec_time::numeric, 2) AS mean_exec_ms,
       round(s.stddev_exec_time::numeric, 2) AS stddev_exec_ms,
       s.rows,
       round(s.rows::numeric / NULLIF(s.calls, 0), 2) AS rows_per_call,
       s.shared_blks_hit,
       s.shared_blks_read,
       s.temp_blks_read,
       s.temp_blks_written,
       s.wal_bytes,
       left(s.query, 500) AS normalized_query_truncated
FROM :"pss_schema".pg_stat_statements AS s
WHERE s.dbid = (SELECT oid FROM pg_database WHERE datname = current_database())
ORDER BY s.total_exec_time DESC
LIMIT 30;
\else
\echo pg_stat_statements is not installed in this database; no extension was created.
SELECT 'Check shared_preload_libraries and managed-service extension support; do not change production configuration during diagnosis.' AS next_step;
\endif

COMMIT;
