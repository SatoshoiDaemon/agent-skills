# Connection engineering and pooling

Connections consume server memory and process/scheduler resources. More connections can lower throughput when they increase contention. Size all pools together and distinguish pool acquisition delay from query execution time.

## Global connection budget

Use the upper-bound calculation:

~~~text
Total application connections =
  sum(instance count × maximum pool size)
~~~

Include APIs, workers, scheduled jobs, migrations, admin/BI sessions, monitoring, health checks, other applications, and peak rolling-deployment surge. Pools may open lazily, so the bound is not a prediction of steady use. Compare it with the real server limit, reserved/admin slots, managed-service limits, memory per backend, failover behavior, and pooler server-pool capacity. Reserve operational access; max_connections is a ceiling, not a target.

## Size from workload and waits

Measure pool-acquisition p50/p95/p99, active/idle clients, waiters, query service time, DB CPU/I/O, lock waits, and errors. A saturated application pool with an underused database may justify a small increase after checking query duration/leaks. A saturated database usually needs less simultaneous work, shorter queries/transactions, or backpressure—not bigger pools.

A starting concurrency estimate can use Little's Law (in-flight work ≈ arrival rate × service time), but bursts, variable service time, locks, and other applications need headroom and load testing. Do not blindly set one pool per core or copy a generic value.

## Prisma 7 and node-postgres

Prisma 7 relational driver adapters use the underlying JavaScript driver's pool. For @prisma/adapter-pg, options are node-postgres pool options, with adapter/version-specific mapping. Official Prisma v7 docs snapshot these defaults: max 10, connectionTimeoutMillis 0, idleTimeoutMillis 10s, and no connection lifetime limit. Prisma 6 used different engine pool defaults and URL parameters. Recheck both docs for an installed version.

connectionTimeoutMillis bounds connection establishment/acquisition behavior in the adapter/driver stack; Prisma operation and transaction timeouts are separate. Verify which layer emitted an error from logs/metrics. Set finite, intentional timeouts so hung connection attempts do not accumulate, but align them with request budgets and transient connection establishment.

Keep one client/pool per process. In serverless systems, estimate maximum concurrent instances and warm processes, cap each pool, and consider a managed or external pooler. Ensure deployment autoscaling and retry behavior do not cause a connection storm. Reuse clients across invocations when the runtime preserves state; disconnect at graceful process shutdown, not after each ordinary request.

## PgBouncer modes and feature compatibility

- **Session pooling** pins a server connection for the client session and supports more session state, at lower multiplexing.
- **Transaction pooling** assigns a server connection only for a transaction. It improves multiplexing but breaks assumptions about state surviving between transactions: SET state, temp tables, session advisory locks, cursors, and other session features need careful review.
- **Statement pooling** is more restrictive and generally incompatible with multi-statement transactions.

Prepared statement behavior depends on PgBouncer version/configuration and driver protocol. Check pool_mode, server version, and prepared statement settings (including max_prepared_statements where supported); do not copy the old Prisma pgbouncer=true workaround without consulting the current Prisma adapter guide.

Keep application traffic on the pooler endpoint and migrations/introspection on a direct connection when required. Migrations may need session-level state or long-running work unsupported by transaction pooling. Avoid exposing both URLs in logs.

## Timeouts, cleanup, and backpressure

Align statement timeout, lock timeout, idle-in-transaction timeout, client acquisition timeout, request deadline, and job lease. A database timeout should leave enough time to unwind and report a bounded error. TCP keepalive detects broken paths but does not release application-held locks or prove a query is healthy.

Detect leaked clients, unreleased transactions, idle-in-transaction sessions, and long connection checkout. On graceful shutdown: stop accepting traffic, stop claiming new jobs, drain in-flight operations, close the ORM/driver pool, then exit before the orchestrator deadline. Rolling deploys need temporary connection headroom or gradual draining.

Connection storms often follow restart loops, autoscaling, failover, synchronized retries, or serverless cold starts. Add bounded exponential backoff with jitter and concurrency limits. Avoid retrying a connection error in an unbounded hot loop.

## Validation

Exercise steady, burst, failover/reconnect, scale-out, and rolling-deployment conditions. Watch acquisition latency, pool queue length, server connection states, CPU/memory, query p95/p99, timeouts, and database recovery. A pool change succeeds only if application latency improves without raising database saturation or harming other clients.
