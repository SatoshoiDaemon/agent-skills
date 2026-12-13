-- Point-in-time, read-only overview for supported PostgreSQL 15-19.
-- Run with psql -X -v ON_ERROR_STOP=1 --dbname "$DATABASE_URL" --file database-health.sql
-- Requires CONNECT and access to the database's statistics; pg_monitor improves visibility.
-- No extensions required. Uses aggregate data only and does not return SQL text or client addresses.
-- Cost: small catalog/statistics reads. Run infrequently during an incident.
-- Sizes/counters are current or since stats reset; this is not a historical growth report.
\pset pager off
\set ON_ERROR_STOP on
BEGIN READ ONLY;

\echo === Server and database ===
SELECT current_database() AS database_name,
       current_setting('server_version') AS server_version,
       pg_postmaster_start_time() AS server_started_at,
       pg_size_pretty(pg_database_size(current_database())) AS database_size_now;

\echo === Connection state in this database ===
SELECT count(*) AS sessions,
       count(*) FILTER (WHERE state = 'active') AS active,
       count(*) FILTER (WHERE state = 'idle') AS idle,
       count(*) FILTER (WHERE state = 'idle in transaction') AS idle_in_transaction,
       count(*) FILTER (WHERE wait_event_type IS NOT NULL) AS waiting,
       max(clock_timestamp() - xact_start)
         FILTER (WHERE xact_start IS NOT NULL) AS oldest_transaction_age
FROM pg_stat_activity
WHERE datname = current_database();

\echo === Connection limits ===
SELECT name, setting, unit, source
FROM pg_settings
WHERE name IN ('max_connections', 'superuser_reserved_connections',
               'reserved_connections', 'statement_timeout',
               'lock_timeout', 'idle_in_transaction_session_timeout')
ORDER BY name;

\echo === Database statistics (cumulative since reset) ===
SELECT d.stats_reset,
       d.xact_commit,
       d.xact_rollback,
       d.deadlocks,
       d.temp_files,
       pg_size_pretty(d.temp_bytes) AS temp_bytes_since_reset,
       round(100.0 * d.blks_hit / NULLIF(d.blks_hit + d.blks_read, 0), 2)
         AS shared_buffer_hit_percent_since_reset
FROM pg_stat_database AS d
WHERE d.datname = current_database();

\echo === Transaction ID age by connectable database ===
SELECT datname,
       age(datfrozenxid) AS xid_age_estimate,
       datallowconn
FROM pg_database
WHERE datallowconn
ORDER BY age(datfrozenxid) DESC;

\echo === Tables needing maintenance review (estimates) ===
SELECT schemaname,
       relname,
       n_live_tup AS estimated_live_tuples,
       n_dead_tup AS estimated_dead_tuples,
       last_autovacuum,
       last_autoanalyze,
       pg_size_pretty(pg_total_relation_size(relid)) AS total_size_now
FROM pg_stat_user_tables
ORDER BY n_dead_tup DESC
LIMIT 15;

COMMIT;
