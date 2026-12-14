# Reading PostgreSQL execution plans

Use EXPLAIN to understand planner choices. Use EXPLAIN ANALYZE only when executing the statement is safe: it runs the query, and writes take effect unless deliberately contained and rolled back. Rollback does not erase every side effect: sequence values, external effects from functions/triggers, locks, WAL, I/O, and resource consumption can remain. A slow or mutating production query can worsen an incident.

## Capture

Begin with:

~~~sql
EXPLAIN (COSTS, VERBOSE, SETTINGS, FORMAT TEXT) SELECT ...;
~~~

For safe representative execution, add ANALYZE, BUFFERS, and where supported WAL:

~~~sql
EXPLAIN (ANALYZE, BUFFERS, WAL, SETTINGS, SUMMARY, TIMING OFF)
SELECT ...;
~~~

TIMING OFF can reduce per-node timing overhead while retaining total execution timing. The exact option availability depends on server version. Capture bind values safely and test multiple parameter classes; do not publish secrets.

## Read bottom-up

- **Node and startup/total cost:** cost units are planner estimates, not milliseconds. Startup cost is work before rows can be emitted; total cost assumes node completion.
- **Estimated rows vs actual rows:** the first large mismatch often explains later bad join/order/memory choices. Actual rows are per loop in many plan displays; multiply by loops to estimate total tuples processed.
- **Planning vs execution time:** high planning time can arise from complex joins, partition count, or query generation. EXPLAIN ANALYZE execution timing excludes client transfer and often ORM hydration.
- **Loops:** repeated inner scans can be efficient for small outer relations and indexed lookups, or disastrous when cardinality is unexpectedly large.
- **Rows Removed by Filter:** large counts indicate work performed then discarded. Check whether a more selective/sargable path is possible; this is not automatically a missing-index diagnosis.
- **Buffers:** shared hits/reads/dirtied/written and local/temp blocks describe buffer activity. Shared reads are PostgreSQL buffer misses, not proof of physical disk reads because OS cache may satisfy them.
- **Heap Fetches:** for index-only scans, high heap fetches indicate pages not all-visible or visibility-map churn.
- **Sort method:** memory sort vs external merge/disk spill; inspect sort keys, input rows, width, and temp blocks.
- **Hash nodes:** buckets/batches/memory and temp activity reveal hash sizing/spill. A multi-batch hash can signal insufficient memory for this plan or unexpectedly many rows.
- **Parallel workers:** compare planned vs launched workers and per-worker row distribution; workers consume shared CPU/I/O and may skew.
- **WAL:** generated WAL, records, and full-page images help compare write amplification. Instrumentation fields vary by version.
- **SETTINGS:** reveals non-default planner-relevant settings for diagnosis; it does not prove a setting caused the plan.

Node times are inclusive of child work. Do not add every node's time. With loops, time and rows are generally reported as per-loop averages; use the plan's conventions. Compare total execution and buffers, not just one node's displayed milliseconds.

## Common signatures

### Cardinality error

Find the earliest node where estimated rows diverge from actual rows. Check stale stats, skew, correlated predicates, expression/cast, parameter class, RLS role, and missing extended statistics. Refreshing statistics can change plans; coordinate it where production plan stability matters.

### Join amplification

Multiply actual inner rows by loops, compare row counts before/after joins, and verify join-key uniqueness and fan-out assumptions. Check indexes for nested loop lookup or whether a hash/merge alternative fits. Do not replace a correct join with a subquery based on syntax preference.

### Costly sort or aggregate

Inspect input rows/width, sort method, hash batches, temp reads/writes, grouping cardinality, and ordering requirements. Reduce unnecessary columns/rows first; consider a workload-matched index only if it avoids a measured sort at acceptable write cost. Work_mem applies multiple times per query and across concurrent queries/workers.

### I/O-bound query

Compare buffers and OS/provider I/O latency, physical relation size, cache state, and concurrent workload. An EXPLAIN shared read can be an OS cache hit. Repeated scans of a large relation, poor locality, and storage saturation need different interventions than one cold-cache run.

### Unstable/parameter-sensitive plans

Compare common and rare parameter values, generic vs custom plan behavior, table growth/statistics changes, and prepared statement/proxy behavior. Consider query decomposition or targeted statistics/index changes. Avoid globally disabling plan features or pinning a plan before identifying the cause and rollback path.

## Choosing evidence safely

Prefer plan-only EXPLAIN for exploratory work. EXPLAIN ANALYZE executes the statement and can take locks, consume CPU/I/O, return huge rows internally, write data, invoke triggers/functions, or hold resources. For DML, use a disposable/representative environment. A transaction plus ROLLBACK may protect ordinary table changes but does not make the experiment harmless. For heavy SELECTs, use a replica only if its data, cache, statistics, configuration, and concurrency are representative.

Normalize and redact plans before sharing. Plans can reveal table names, predicates, constants, tenant keys, and schema. Store a baseline with server version, settings, parameter class, data volume, role, and timestamp.
