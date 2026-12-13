-- Read-only connection distribution for supported PostgreSQL 15-19.
-- Run with psql -X -v ON_ERROR_STOP=1 --dbname "$DATABASE_URL" --file connection-analysis.sql
-- Requires access to pg_stat_activity; pg_monitor/pg_read_all_stats may be needed for full visibility.
-- Avoids client addresses and query text. State/duration are a point-in-time snapshot.
-- Cost: small statistics-view scans.
\pset pager off
\set ON_ERROR_STOP on
BEGIN READ ONLY;

\echo === Sessions grouped by database, role, application, state, and wait ===
SELECT datname,
       usename,
       COALESCE(application_name, '') AS application_name,
       backend_type,
       COALESCE(state, '(no client state)') AS state,
       COALESCE(wait_event_type, '') AS wait_event_type,
       COALESCE(wait_event, '') AS wait_event,
       count(*) AS sessions,
       max(clock_timestamp() - xact_start)
         FILTER (WHERE xact_start IS NOT NULL) AS oldest_transaction_age,
       max(clock_timestamp() - query_start)
         FILTER (WHERE state = 'active' AND query_start IS NOT NULL) AS oldest_active_query_age
FROM pg_stat_activity
GROUP BY datname, usename, application_name, backend_type, state, wait_event_type, wait_event
ORDER BY sessions DESC, datname, application_name;

\echo === Long transactions and idle-in-transaction sessions ===
SELECT pid,
       datname,
       usename,
       COALESCE(application_name, '') AS application_name,
       state,
       wait_event_type,
       wait_event,
       xact_start,
       clock_timestamp() - xact_start AS transaction_age,
       query_start
FROM pg_stat_activity
WHERE xact_start IS NOT NULL
ORDER BY xact_start
LIMIT 100;

COMMIT;
