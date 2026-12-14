-- Read-only live blocking graph and long-transaction snapshot for supported PostgreSQL 15-19.
-- Run with psql -X -v ON_ERROR_STOP=1 --dbname "$DATABASE_URL" --file lock-analysis.sql
-- Requires visibility into relevant pg_stat_activity/pg_locks rows; pg_monitor may be needed.
-- Does not expose SQL text or client IPs. Use privileged, approved follow-up to inspect statements.
-- Cost: small activity/lock scans. Snapshot only; blockers can change immediately.
\pset pager off
\set ON_ERROR_STOP on
BEGIN READ ONLY;

\echo === Blocked sessions and their current blockers ===
SELECT blocked.pid AS blocked_pid,
       blocked.datname,
       blocked.usename AS blocked_user,
       COALESCE(blocked.application_name, '') AS blocked_application,
       blocked.state AS blocked_state,
       blocked.wait_event_type,
       blocked.wait_event,
       clock_timestamp() - blocked.query_start AS blocked_query_age,
       clock_timestamp() - blocked.xact_start AS blocked_transaction_age,
       blocker.pid AS blocking_pid,
       blocker.usename AS blocking_user,
       COALESCE(blocker.application_name, '') AS blocking_application,
       blocker.state AS blocking_state,
       blocker.wait_event_type AS blocker_wait_event_type,
       blocker.wait_event AS blocker_wait_event,
       clock_timestamp() - blocker.xact_start AS blocker_transaction_age
FROM pg_stat_activity AS blocked
CROSS JOIN LATERAL unnest(pg_blocking_pids(blocked.pid)) AS blocking(pid)
LEFT JOIN pg_stat_activity AS blocker ON blocker.pid = blocking.pid
ORDER BY blocked.xact_start NULLS LAST, blocked.query_start NULLS LAST;

\echo === Long open transactions and idle-in-transaction sessions ===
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
