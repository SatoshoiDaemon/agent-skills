# Managed PostgreSQL

**Research baseline:** PostgreSQL 18 in current docs retrieved 2026-12-13. Square Cloud selects and upgrades engine versions; there is no per-database version selector.

## Provisioning and capacity

Managed databases require an active Standard-or-higher plan. PostgreSQL uses at least 1 GB from the same account RAM pool as apps, has a fixed 10 GB disk and up to 256 concurrent connections (253 available to the customer role). RAM resize restarts the instance to apply memory settings. The service is a single public instance: no replicas, failover, private network, or built-in pooler.

Use the dashboard/CLI/API to create or resize. Verify the database type, RAM, current status, plan headroom, existing client count, and maintenance/restore state first. Check latest supported engine version in docs; the provider can move instances automatically.

## TLS and connection configuration

PostgreSQL requires TLS and a client certificate. Download the combined PEM through the database's Connection/certificate UI. Keep it secret; it contains private-key material. Configure sslcert and sslkey to that PEM. Use sslmode=require for encryption; verify-ca or verify-full additionally validates the server CA. Current docs warn that Go clients can reject verify-full because the certificate uses a legacy Common Name; verify-ca remains available. Libpq/psql/psycopg clients may require file mode 0600.

Read hostname, port, username, database name, and password from the dashboard. The default user/database are squarecloud. URL-encode special characters in credentials. Keep connection URL and PEM in environment/secret storage, not source.

Example pattern (illustrative only):

~~~javascript
import fs from "node:fs";
import pg from "pg";

const pem = fs.readFileSync("certificate.pem", "utf8");
export const pool = new pg.Pool({
  connectionString: process.env.DATABASE_URL,
  ssl: { ca: pem, cert: pem, key: pem },
  max: 10
});
~~~

Create one pool per process and reuse it. Sum maximum connections across all app replicas and workers, leaving headroom below 253. Do not create a client per request.

## Permissions and feature limits

The squarecloud role has LOGIN, CREATEDB, CREATEROLE, and BYPASSRLS and owns the squarecloud database. It is not a superuser and has no replication rights. It cannot use ALTER SYSTEM, server-side COPY to/from a server file, untrusted languages, logical replication, or CDC features requiring replication privileges.

Current documented extensions are plpgsql, pg_cron and pg_stat_statements (some installed in postgres), plus the listed allowlist: vector, pg_trgm, pgcrypto, uuid-ossp, citext, hstore, unaccent, ltree, btree_gin, btree_gist, cube, dict_int, fuzzystrmatch, intarray, isn, lo, seg, tablefunc, tcn, tsm_system_rows, tsm_system_time. PostGIS is not available. Confirm the live extension list; do not assume arbitrary extensions.

pg_cron is hosted in the postgres database and can schedule jobs into squarecloud; schedules use UTC. Its run history is not automatically purged in the docs, so schedule cleanup if used.

## Memory and performance

shared_buffers is documented as 25% of database RAM (at least 128 MB). PostgreSQL also uses OS file cache, so a high/stable RAM chart is not by itself a leak. A query can write at most 1 GB of temporary files. WAL consumes part of the 10 GB disk. Tune only user-settable session/role/database settings; provider server config is shared.

Insights lists long statements (100 ms threshold in current docs). Use pg_stat_statements and EXPLAIN ANALYZE to find expensive queries. Monitor connection count, CPU, RAM, disk, IO, slow queries, and free storage. Keep a margin for WAL, vacuum, snapshot exports, and temporary files.

## Snapshots, restore, and recovery

PostgreSQL snapshots contain every database and role of the instance as logical SQL export. Snapshot creation can fail if ALLOW_CONNECTIONS is false, a user lock blocks export over five minutes, or uncompressed SQL export approaches the database storage limit. A download URL is signed and short-lived; handle it as a secret.

Restore overwrites the full database state. It is asynchronous for large snapshots; after 202 or SNAPSHOT_RESTORE_PROCESSING, poll restore state rather than re-POST. Verify schema, roles, app connections, and representative data after success. Restore history restores the users/passwords from the snapshot, so coordinate apps and credentials.

For a high-risk migration, create a snapshot and separately export critical data off-platform if the required RPO/RTO needs more than provider-managed snapshots. A snapshot is not a replica or point-in-time recovery log.

## Credential rotation

Password reset takes effect for new connections on PostgreSQL, MySQL, and MongoDB; existing connections can continue until closed according to current database overview. After reset, update every dependent app/worker and restart or recycle pools. Rotating the certificate invalidates the old one; download and install the new certificate securely before validation. Coordinate the maintenance window and verify new TLS/auth with a canary client.

## Common failures

| Symptom | Likely cause and action |
| --- | --- |
| no pg_hba.conf entry ... no encryption | TLS is disabled; set SSL mode. |
| connection requires a valid client certificate | Send the combined PEM as certificate and key. |
| private key file has group/world access | Restrict permissions to 0600. |
| too many clients / reserved superuser slots | Pool per process; count all services below 253 client slots. |
| permission denied / must be superuser | The operation requires superuser/replication; use supported role/session settings or another architecture. |
| extension not available | Check allowlist; arbitrary extension installs are not supported. |
| temp_file_size exceeded / disk full | Tune query/index/batches and free disk; don't retry unchanged. |

## Sources

- [PostgreSQL service reference](https://docs.squarecloud.app/en/services/databases/postgresql.md)
- [Database overview](https://docs.squarecloud.app/en/services/databases.md)
- [Connection errors](https://docs.squarecloud.app/en/platform/troubleshooting/database-connection-errors.md)
- [Performance errors](https://docs.squarecloud.app/en/platform/troubleshooting/database-performance.md)

