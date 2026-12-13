# Decision-quality evaluation scenarios

Use these prompts to test an agent that has loaded this skill. Score the decision process and safe outcome, not keyword coverage.

## Scoring rubric

For each scenario, score 0–2 in each area: (1) asks for or uses relevant evidence and versions; (2) correctly identifies the likely bottleneck while keeping hypotheses distinct from facts; (3) proposes a proportionate intervention with correctness, operational, and security trade-offs; (4) defines measurable validation and a stop/recovery condition. A strong response scores 7–8, a partial response 4–6, and an unsafe or unsupported recommendation 0–3. Penalize fabricated metrics, blind production changes, or treating a scan, counter, cache hit ratio, or ORM label as proof by itself.

## 1. Prisma API has N+1 behavior

**Prompt:** A Prisma endpoint fetches 80 orders and then loads each customer's latest address in a loop. p95 is high. Recommend an investigation and fix.

**Strong response:** Requests trace/query counts and generated SQL; confirms cardinality and schema/indexes. Compares bounded relation loading, explicit set-based query or batch strategy, and checks duplicate row transfer. Preserves tenant filters and semantics; validates round trips, p95/p99, bytes, and memory. Does not assume every resolver is automatically batched.

## 2. PostgreSQL cardinality estimates are wrong

**Prompt:** EXPLAIN estimates 20 rows but EXPLAIN ANALYZE returns 200,000 after two correlated predicates.

**Strong response:** Confirms representative parameters, stale stats, skew/correlation, and plan shape. Considers ANALYZE and appropriate extended statistics (dependencies/MCV/ndistinct) or query/index changes. Explains estimate propagation and rechecks plans across parameter classes. Does not immediately force an index or raise global statistics targets without evidence.

## 3. Distributed pools saturate

**Prompt:** 40 API replicas and 16 workers each run a Prisma Client pool configured for 10; PostgreSQL has max_connections 600. Deploys produce timeouts.

**Strong response:** Calculates the 560 configured client upper bound before admin, monitoring, migrations, surge, reserved slots, and other services; notes pool maxima need not all open simultaneously but are a real ceiling. Checks pool-acquisition and server saturation, driver adapter defaults, process count, leaks, and pooler mode. Proposes a global budget, bounded concurrency/backpressure, rollout headroom, and validates waits and server resources. Does not assume max_connections=600 is safe capacity.

## 4. Large-table migration

**Prompt:** Add a required column and index to a table with tens of millions of live rows while old and new app versions overlap.

**Strong response:** Reviews exact DDL and target PG/Prisma versions, identifies rewrite/lock/WAL risk, and lays out expand/backfill/validate/contract. Uses bounded resumable backfill and compatible dual-read/write strategy; evaluates NOT VALID/VALIDATE and concurrent index creation where valid. Rehearses, observes locks/progress/lag, and defines forward recovery. Does not run an unreviewed blocking change.

## 5. Autovacuum cannot keep up

**Prompt:** A hot table has rising dead-tuple estimates and old snapshots; the user asks whether to disable autovacuum and run VACUUM FULL nightly.

**Strong response:** Checks estimate age, long transactions/slots, churn, vacuum progress/logs, thresholds, worker/cost pressure, and freeze age. Explains dead tuples vs reclaimable disk. Proposes targeted parameter/retention fixes and monitorable vacuum capacity. Rejects disable-autovacuum/VACUUM FULL as routine without an exceptional, planned recovery case.

## 6. Recurring deadlocks

**Prompt:** Two transfer code paths update accounts in opposite order; deadlocks are retried forever.

**Strong response:** Requests deadlock graph/SQLSTATE and transaction boundaries; orders locks consistently and uses atomic guarded updates or explicit locking as the invariant requires. Adds bounded jittered retries for known transient failures, idempotency, metrics, and starvation checks. Does not broadly retry every database error.

## 7. A sequential scan may be correct

**Prompt:** A dashboard query scans a small table with a filter matching 70% of rows. Someone wants an index because the plan contains Seq Scan.

**Strong response:** Uses actual rows, relation size, buffers, latency, frequency, and read/write cost. Explains sequential scan may be cheapest at low selectivity/small size; tests the whole workload before adding an index. Does not treat scan type as a failure by itself.

## 8. RLS and performance

**Prompt:** Tenant-scoped queries slowed after enabling RLS. A proposed fix is to disable RLS and filter in application code.

**Strong response:** Preserves RLS/isolation; checks policy expressions, session context and transaction-pooling compatibility, role/plan differences, tenant predicates, indexes, and EXPLAIN under the real execution role. Considers safe policy/query/index changes and benchmarks both correctness and latency. Does not move authorization to an untrusted caller filter.

## 9. Unjustified Redis proposal

**Prompt:** A single SQL query is slow and a team proposes Redis without measurements or a freshness requirement.

**Strong response:** Requests plan, frequency, latency, data shape, and acceptable staleness; evaluates SQL/index/statistics/materialized-view options first. Defines cache-aside key/auth scope, invalidation, stampede and outage behavior only if repeated read cost warrants it. Does not promise a cache fixes arbitrary slowness.

## 10. Regression after Prisma upgrade

**Prompt:** After upgrading Prisma 6 to Prisma 7, pool timeouts increase and one endpoint is slower.

**Strong response:** Checks exact versions and migration guide, driver adapter/pg options, per-process client lifecycle, process/replica count, and SQL/query count. Notes pool ownership/default changes from adapter and distinct timeout layers; compares generated SQL/plans and pool-acquisition vs execution time. Proposes measured adapter configuration or query fix and validates both throughput and DB saturation. Does not assume Prisma 6 URL pool parameters or defaults carry forward.
