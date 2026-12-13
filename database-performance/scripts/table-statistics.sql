-- Read-only table size and activity snapshot for supported PostgreSQL 15-19.
-- Run with psql -X -v ON_ERROR_STOP=1 --dbname "$DATABASE_URL" --file table-statistics.sql
-- Requires catalog/statistics visibility; no extension required.
-- Cost: aggregate statistics reads and size lookups for user tables.
-- Tuple counts and n_dead_tup are estimates; size is current size, not growth history.
\pset pager off
\set ON_ERROR_STOP on
BEGIN READ ONLY;

SELECT s.schemaname,
       s.relname AS table_name,
       pg_size_pretty(pg_relation_size(s.relid)) AS heap_size_now,
       pg_size_pretty(pg_table_size(s.relid)) AS table_and_toast_size_now,
       pg_size_pretty(pg_indexes_size(s.relid)) AS indexes_size_now,
       pg_size_pretty(pg_total_relation_size(s.relid)) AS total_size_now,
       s.n_live_tup AS estimated_live_tuples,
       s.n_dead_tup AS estimated_dead_tuples,
       s.seq_scan,
       s.seq_tup_read,
       s.idx_scan,
       s.idx_tup_fetch,
       s.n_tup_ins,
       s.n_tup_upd,
       s.n_tup_del,
       s.n_tup_hot_upd,
       s.last_vacuum,
       s.last_autovacuum,
       s.last_analyze,
       s.last_autoanalyze
FROM pg_stat_user_tables AS s
ORDER BY pg_total_relation_size(s.relid) DESC
LIMIT 200;

COMMIT;
