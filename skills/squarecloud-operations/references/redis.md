# Managed Redis

**Research baseline:** Redis 8 in current docs retrieved 2026-12-13. Verify the current release and features before migration.

## Provisioning and connection

Requires Standard-or-higher plan. Minimum 512 MB RAM, fixed 10 GB disk, up to 256 clients. Public TLS-only endpoint, no private network, replica, failover, or built-in pooler. Connect with rediss://; a client certificate is not required. If verifying server trust, use the PEM as CA.

One logical DB exists (index 0); SELECT 1 is invalid. Use key prefixes instead. Idle clients are disconnected after 300 seconds. Use client reconnect/health checks and one shared client per process. Extra ACL users cannot be created.

## Command surface and modules

Data commands, scripts/Functions, pub/sub, MULTI/EXEC, SCAN, and SLOWLOG are documented. Admin commands including FLUSHALL, FLUSHDB, SHUTDOWN, CONFIG, DEBUG, ACL, REPLICAOF/SLAVEOF, FAILOVER, and SCRIPT DEBUG are blocked. Do not assume unrestricted Redis administration or configurable eviction/notifications.

Built-in modules currently include Search/Query (FT.*), JSON, TimeSeries, probabilistic commands, and vector sets. Verify the current platform docs before depending on module versions or commands.

## Memory and persistence

Redis may use up to 90% of allocated RAM for data. The policy is noeviction: writes fail when maxmemory is reached; reads continue. Add TTLs for cache keys and budget memory for data that must remain. Changing RAM restarts Redis.

Current docs describe RDB persistence every 60 seconds after a write and no append-only file. A crash or OOM stop can lose up to roughly the most recent 60 seconds of writes. A save needs free disk about the size of the data. If the save fails, writes may return MISCONF and snapshots can fail. Redis is not a durable primary store for data that cannot tolerate this recovery point.

Avoid KEYS and huge HGETALL/SMEMBERS results. Use SCAN/HSCAN/SSCAN. Large unread client replies can be disconnected. Check slowlog and memory metrics before resizing.

## Snapshots and credentials

A Redis snapshot represents its saved data file. Restore keeps the database's current password, unlike several other DB restore semantics. The restore overwrites data and may be asynchronous. Verify key counts, TTLs, application reads/writes, and restore state afterward.

Password reset restarts Redis and drops all clients for a short period. Update dependent app secrets and reconnect pools. Rotate credentials through the API/dashboard/CLI and verify a fresh TLS connection.

## Common failures

| Symptom | Meaning and action |
| --- | --- |
| Immediate close/timeout with redis:// | Use rediss:// and TLS CA settings. |
| OOM command not allowed | noeviction memory full; expire cache keys, delete data, or resize. |
| MISCONF unable to persist | Free disk/memory and let an RDB save succeed; verify before writes resume. |
| DB index out of range | Use key prefixes in logical database 0. |
| NOPERM | Command is intentionally blocked; use supported operations such as SCAN plus UNLINK. |
| max number of clients reached | Reuse one client per process and lower summed connection pools. |

## Sources

- [Redis service reference](https://docs.squarecloud.app/en/services/databases/redis.md)
- [Database overview](https://docs.squarecloud.app/en/services/databases.md)
- [Connection errors](https://docs.squarecloud.app/en/platform/troubleshooting/database-connection-errors.md)
- [Performance errors](https://docs.squarecloud.app/en/platform/troubleshooting/database-performance.md)

