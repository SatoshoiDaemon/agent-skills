# Managed MySQL

**Research baseline:** MySQL 9 in current docs retrieved 2026-12-13. Provider controls engine version and upgrades existing databases automatically.

## Provisioning and topology

Requires an active Standard-or-higher plan. Minimum 1 GB RAM, fixed 10 GB storage, up to 256 client connections. The plan RAM is shared with apps. MySQL is one public TLS-only instance with no replicas, failover, private network, or built-in connection pooler. Resizing RAM restarts it. Verify current version/upgrade state and app headroom before resizing or changing server settings.

## TLS, auth, and connection pooling

Copy the connection URL from the dashboard. TLS is required; a client certificate is not required. Use ssl-mode=REQUIRED, or VERIFY_CA and the provider PEM as CA. The server requires caching_sha2_password; old drivers such as the Node mysql package may fail. Use a current connector such as mysql2.

The default squarecloud user manages its own databases/users/routines/events with broad grants, but is not an unrestricted server administrator. It cannot use server-side LOAD DATA INFILE/SELECT INTO OUTFILE, FLUSH PRIVILEGES, SHOW ENGINE INNODB STATUS, or replication. GRANT/CREATE USER/ALTER USER take effect without FLUSH PRIVILEGES.

One shared pool per process. Budget total pool connections across every app, worker, and instance below the 256 maximum with margin.

~~~javascript
import fs from "node:fs";
import mysql from "mysql2/promise";

export const pool = mysql.createPool({
  uri: process.env.DATABASE_URL,
  ssl: { ca: fs.readFileSync("certificate.pem", "utf8") },
  connectionLimit: 10
});
~~~

## Configuration and performance

The current docs state no binary log, so replication, Debezium-style CDC, and point-in-time recovery are unavailable. InnoDB buffer pool follows RAM by default; on documented sizes: 128 MB at 1 GB, 640 MB at 2 GB, 1664 MB at 4 GB. Changing RAM restarts MySQL. User SET PERSIST is available within allocation, but provider updates/restores can reset custom values; re-check after upgrades and restores.

max_allowed_packet is 64 MB. Slow query insight uses a 100 ms threshold; raw mysql.slow_log can be enabled but consumes disk and does not automatically expire. Disable and truncate it after investigation. Use EXPLAIN, indexes, bounded batches, and monitor disk before imports.

When importing an external dump, remove administrative DEFINER clauses or replace them with the Square Cloud user; dumps often refer to root@localhost. Large SQL exports are uncompressed and near-10 GB DBs may not snapshot.

## Snapshots and migrations

A DB snapshot contains schemas, routines, triggers, events, and users. It is consistent for InnoDB within the export transaction, not guaranteed for MyISAM. An application snapshot does not protect DB data. Before a destructive migration: snapshot/export DB, test restore or migration in a separate database if possible, run migration once, and verify schema/data. Restore replaces the whole DB; after an asynchronous 202 poll restore state and never repeat the restore POST.

Provider-managed snapshots are not binary logs or PITR. If write RPO must be below snapshot interval, design a separate export/replication path supported by the engine and platform limitations.

## Credential rotation

New password is used for new connections; existing connections may remain until they close. Update app environment values incrementally, restart/recycle app pools, and verify a new connection. For certificate rotation, securely obtain the new certificate and update clients before removing old local copies. Schedule downtime if all clients cannot switch without overlap.

## Common failures

| Error | Response |
| --- | --- |
| insecure transport prohibited | Enable TLS. |
| ER_NOT_SUPPORTED_AUTH_MODE | Update driver to caching_sha2_password support. |
| Too many connections | Reuse one per-process pool and reduce aggregate pool sizes. |
| ERROR 1227 / missing admin privilege | Remove unsupported admin statements and DEFINER clauses. |
| max_allowed_packet exceeded | Split statements/rows below 64 MB. |
| table full / disk full | Reduce data, indexes, or slow logs; fixed 10 GB storage cannot be expanded independently. |

## Sources

- [MySQL service reference](https://docs.squarecloud.app/en/services/databases/mysql.md)
- [Database overview](https://docs.squarecloud.app/en/services/databases.md)
- [Connection errors](https://docs.squarecloud.app/en/platform/troubleshooting/database-connection-errors.md)
- [Performance errors](https://docs.squarecloud.app/en/platform/troubleshooting/database-performance.md)

