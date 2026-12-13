# Managed MongoDB

**Research baseline:** MongoDB 9 in current docs retrieved 2026-12-13. The provider manages its release and may move existing instances automatically.

## Provisioning and topology

Requires an active Standard-or-higher plan, minimum 1 GB RAM, fixed 10 GB disk, and up to 256 simultaneous connections. The service is a single standalone server without a replica set or oplog; it cannot be converted to a replica set. There is no private network, replica, built-in failover, or managed pooler.

**Standalone consequences:** multi-document transactions and change streams are unavailable. Prisma's MongoDB connector requires a replica set and is not supported here. Single-document atomic updates ($set, $inc, $push, findOneAndUpdate) remain available. Do not design around replica-set elections, oplog consumers, CDC, or transaction sessions.

## TLS and authentication

Require TLS and the client certificate from the dashboard. Configure tls=true and point both tlsCAFile and tlsCertificateKeyFile to the combined PEM. The default user authenticates against admin; if the URL selects a different database, include authSource=admin. Keep the PEM and URI in secrets, never in source.

~~~javascript
import { MongoClient } from "mongodb";

export const client = new MongoClient(process.env.MONGO_URL, {
  tls: true,
  tlsCAFile: "certificate.pem",
  tlsCertificateKeyFile: "certificate.pem",
  maxPoolSize: 10
});
~~~

Use one MongoClient per process. Each pool adds two monitoring connections; aggregate across all processes below 256 connections.

## Permissions and diagnostics

The default user has readWriteAnyDatabase and dbAdminAnyDatabase, but cannot create users/roles or use serverStatus, currentOp, top, hostInfo, setParameter, or shutdown. Use db.stats(), $collStats, explain(), and the profiler rather than admin monitoring tools that depend on serverStatus.

WiredTiger cache sizing is provider-managed: current docs describe the larger of half of RAM minus 1 GB and 256 MB. The allocator can retain freed memory, so a high steady RAM chart is not automatically a leak. Profiler records operations at or above the documented 100 ms threshold; use explain("executionStats") and indexes.

## Persistence, snapshots, and recovery

MongoDB has 10 GB total storage, including diagnostic data. When full, the server may stop and require a manual start after freeing data. Snapshot export is compressed and covers all DBs/users, but without an oplog it is not point-in-time consistent if writes continue. Quiesce writes for a consistent migration backup when possible.

Managed version upgrades can occur without a user-selected version. Before upgrading a production workload, verify the current release/upgrade notice and take a verified snapshot. Restore only a matching engine snapshot; large restores can continue asynchronously. Verify collections, indexes, users, and application-level reads/writes after completion.

Resize behavior differs from other engines in the current database overview: MongoDB keeps running when RAM changes. Verify live behavior and status rather than assuming a restart. Password reset affects new connections; recycle clients to prove the new secret works.

## Common failures

| Symptom | Likely cause and action |
| --- | --- |
| TLS handshake / MongoServerSelectionError | Enable TLS and provide client cert plus CA. |
| Authentication failed for named DB | Set authSource=admin or use provider URL as supplied. |
| Transaction numbers require replica set | Replace multi-document transaction design with atomic single-document updates or choose a service with replica sets. |
| Change streams require replica set | Use application-level notification/queue design or another database. |
| not authorized on admin | The command needs unsupported user administration/server privileges. |
| MongoNetworkError to external Atlas after restart | App egress IP is dynamic; verify target allowlist and prefer a supported managed topology. |

## Sources

- [MongoDB service reference](https://docs.squarecloud.app/en/services/databases/mongodb.md)
- [Database overview](https://docs.squarecloud.app/en/services/databases.md)
- [Connection errors](https://docs.squarecloud.app/en/platform/troubleshooting/database-connection-errors.md)
- [Performance errors](https://docs.squarecloud.app/en/platform/troubleshooting/database-performance.md)

