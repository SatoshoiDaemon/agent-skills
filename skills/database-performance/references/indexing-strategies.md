# Index engineering

An index is a maintained data structure with a workload cost. Propose it from observed predicates, joins, ordering, operator semantics, data distribution, and write mix. Confirm the target PostgreSQL major and provider capabilities.

## Access methods

| Method | Typical use | Limits to check |
|---|---|---|
| B-tree | Equality, range, ordering, uniqueness, common FK lookups | Leftmost key/order matters; low selectivity may favor a scan |
| Hash | Equality comparisons | No range/order use; B-tree is usually the default unless workload evidence supports hash |
| GIN | Inverted membership/search: arrays, JSONB operators, full-text | Large/write-heavy maintenance; operator-class specific |
| GiST | Extensible search, ranges, geometric/spatial and similarity operators | Semantics and operator class determine supported strategy |
| SP-GiST | Partitioned search structures such as tries/quadtree/k-d trees | Specialized distribution/operator support |
| BRIN | Very large tables whose physical order correlates with indexed values | Summarizes page ranges; poor correlation or tiny tables can make it ineffective |

Do not choose by name alone. Verify the operator class supports the query operator; JSONB GIN operator classes, for example, support different query sets.

## Composite B-tree design

Start from the query:

~~~sql
SELECT id, total
FROM orders
WHERE tenant_id = $1 AND status = $2
ORDER BY created_at DESC, id DESC
LIMIT 50;
~~~

A plausible index is (tenant_id, status, created_at DESC, id DESC), because equality restrictions precede the ordering keys for this pattern. It is not universal: status cardinality, other query shapes, range predicates, sort direction/null ordering, and write cost can change the choice.

B-tree can efficiently use leading columns and may use later columns to filter, but a multicolumn index is not a bag of independent indexes. Equality constraints on leading keys followed by a range/order key are a common pattern. PostgreSQL versions continue to improve skip-scan behavior; do not rely on it without checking the target version and plan.

Estimate selectivity with realistic data. Correlated tenant/status values can make independent column statistics inaccurate. Extended stats may improve estimates but do not create an access path.

## Partial, expression, and covering indexes

Partial index:

~~~sql
CREATE INDEX CONCURRENTLY orders_open_by_tenant_created_idx
ON orders (tenant_id, created_at DESC)
WHERE status = 'open';
~~~

The query predicate must imply the index predicate in a form the planner can prove. Generic parameterized predicates may not prove a literal partial condition; test the actual prepared query.

Expression index:

~~~sql
CREATE INDEX CONCURRENTLY customer_lower_email_idx
ON customer (lower(email));
~~~

Queries must use a compatible expression, collation, and operator. Expression indexes add computation and write maintenance.

Covering index with INCLUDE stores extra non-key columns in leaf tuples:

~~~sql
CREATE INDEX CONCURRENTLY invoice_lookup_idx
ON invoice (tenant_id, invoice_no)
INCLUDE (issued_at, amount);
~~~

Included columns cannot guide search/order as key columns do. Wider leaf pages consume space and increase write/cache/WAL costs. Index-only scans still depend on visibility-map coverage; INCLUDE cannot guarantee they avoid heap access.

Unique indexes enforce an invariant and can support reads; do not remove them as a tuning experiment. Foreign keys do not automatically create an index on the referencing columns in PostgreSQL. Add one when parent deletes/updates or child lookups need it, based on workload and cascade behavior.

## Ordering, operator classes, and nulls

Align key order and ASC/DESC/null ordering with query requirements. PostgreSQL can scan a B-tree backward, but mixed ordering across multiple columns may need explicit index order. Collation, text pattern operator classes, range types, and extensions alter operators and sort semantics. Explain the real query and confirm collation/operator-class details rather than assuming a plain B-tree matches.

## Index-only scans and deduplication

An index-only plan requires every referenced column to be in the index (key or INCLUDE) and enough heap pages marked all-visible. Heap fetches can erase the expected advantage. B-tree deduplication can compress duplicate key values in supported cases, but unique indexes and some index configurations limit it. It is an implementation optimization, not a reason to add an index.

## Write amplification, redundancy, and removal

Every index consumes disk/cache, must be updated, generates WAL, and can increase vacuum and backup work. Redundant-prefix candidates need careful review: uniqueness, predicates, operator classes, collation, sort direction, expressions, INCLUDE columns, and workload coverage matter. Similar-looking indexes are not necessarily equivalent.

Use pg_stat_user_indexes counters only as one signal. Statistics reset; standby reads may not be included as expected; indexes can serve constraints, rare emergency queries, FK enforcement, or seasonal reports. Observe across representative peaks and query logs. Compare index definitions, constraints/dependencies, plans, and write amplification. Never automatically drop an index from low idx_scan.

## Concurrent index operations

CREATE INDEX CONCURRENTLY allows normal writes during much of the build but performs multiple scans/waits, can take longer, consumes CPU/I/O/WAL, and can leave an invalid index after failure. Inspect catalog validity after failure and clean up deliberately.

REINDEX CONCURRENTLY similarly reduces blocking but has extra space and work requirements and version/partition limitations. Check disk headroom, replica lag, provider support, and maintenance windows. Concurrent is not free or riskless.

## Design and validation procedure

1. Rank the query by total latency/calls and measure result cardinality.
2. Read its plan with actual rows, loops, buffers, filtering, sort, and heap fetches.
3. Inventory overlapping indexes and write/update frequency.
4. State the key order/predicate/operator class and why it matches the access path.
5. Estimate added bytes and write/vacuum/WAL cost.
6. Build safely in staging or with an approved online method.
7. Compare the target query and mixed workload; inspect actual index use over a representative interval.
8. Retain or revert based on evidence, constraints, and operational need.
