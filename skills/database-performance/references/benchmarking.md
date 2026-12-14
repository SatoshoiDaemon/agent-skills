# Reproducible performance benchmarking

A benchmark is useful only when workload, data, environment, and comparison are documented. Separate database-engine behavior from application/ORM, network, and pool behavior.

## Workload and dataset

Record schema, row counts, data size, key/value cardinality, skew, correlations, null rate, tenant size distribution, and index state. Generate data that resembles production shape; uniform random data often hides hot keys and correlated predicates.

Define read/write ratio, request mix, transaction boundaries, result sizes, think time, arrival rate, concurrency, and burst pattern. Include background jobs, autovacuum, replication, and competing clients when they matter. Keep a reproducible seed or anonymized representative dataset; protect sensitive data.

## Execution protocol

Record hardware/service tier, server and client versions, extensions, settings, driver/ORM adapter, pooler mode, region/network, and cache state. Warm up JIT/connection pools/caches separately. Run cold-cache and warm-cache experiments as separate named tests; do not claim a cold run unless caches were controlled.

Run multiple repetitions with fixed duration and load, avoid changing multiple variables at once, and report variance. Include steady-state plus ramp-up/burst and recovery tests. Repeat at realistic data volume and concurrency. Avoid tests on production unless the user has approved a safe load window and limits.

## pgbench

Initialize a disposable test database and use a scale appropriate to the target:

~~~sh
pgbench -i -s 100 testdb
pgbench -c 16 -j 4 -T 300 -P 10 -r testdb
~~~

The default workload is TPC-B-like, not an application's workload. Use custom scripts and prepared/unprepared modes to model actual SQL, skew, and transaction mix. The scale factor and connection count must be chosen from environment capacity. Run initialization only against a disposable target; it creates/replaces benchmark objects. Use application-level load tests for ORM, pool acquisition, serialization, and endpoint behavior.

## Metrics

Prioritize:

- Endpoint/query latency p50, p95, p99 and throughput.
- Error/timeout rate and transaction retry rate.
- Query count per request and rows/bytes returned.
- Pool acquisition/wait latency and queue depth.
- Lock wait and deadlock rate.
- CPU, memory, storage I/O/latency, temp-file use.
- Buffer hits/reads, WAL rate, replication lag.
- Table/index size and maintenance activity.

Average latency hides tails. A faster query under one connection can be slower under concurrency if it increases CPU or lock contention. Compare mixed workload and resource cost.

## Reporting

State baseline and candidate versions/configurations, exact commands, dataset, duration, concurrency, cache state, repetitions, measurement window, and uncertainty. Report raw observed metrics and trade-offs; never invent a percentage or imply causation from a noisy run. Include regressions, workload limits, and whether results represent server-only or end-to-end performance.
