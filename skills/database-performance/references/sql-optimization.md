# SQL optimization and query engineering

Optimize semantic work, transferred rows, and round trips together. A shorter statement is not necessarily cheaper; compare plans and behavior on representative data.

## Predicate shape and selectivity

Keep the indexed column exposed to an operator the planner can use. A non-sargable example:

~~~sql
WHERE date_trunc('day', created_at) = DATE '2026-12-13'
~~~

For a timestamp column, a range usually preserves a plain B-tree access path:

~~~sql
WHERE created_at >= TIMESTAMPTZ '2026-12-13 00:00:00-03'
  AND created_at <  TIMESTAMPTZ '2026-12-14 00:00:00-03'
~~~

The bound must reflect the business timezone and column type. Alternatively, an expression index may fit a stable expression used repeatedly. Avoid casting an indexed column to a different type or applying a function unless the matching operator class/expression index exists. Check implicit casts, collations, NULL semantics, and prepared parameter types; a rewrite that changes any of these can change results.

Predicate pushdown reduces intermediate rows by filtering close to their source. Apply selective filters before expensive joins/aggregations when equivalent. PostgreSQL can reorder joins and push conditions itself; parentheses or CTE syntax do not guarantee a physical order. Read EXPLAIN before forcing a rewrite.

Selectivity is the fraction of rows expected to satisfy a predicate. High selectivity in index terminology often means few rows match; low selectivity means many. Actual selectivity depends on skew and correlation, not just column type or cardinality. A scan returning most rows may favor sequential I/O; an index is not automatically superior.

## Joins, subqueries, and CTEs

Nested-loop joins are useful when the outer side is small and the inner lookup has an efficient index. Hash joins build a hash table for one side and often suit larger equality joins that fit memory. Merge joins can be effective for compatible sorted inputs. Join ordering changes intermediate cardinality and work; inspect row estimates and loops rather than prescribing one join type.

EXISTS expresses a semijoin test without requiring duplicate-producing rows:

~~~sql
SELECT c.id
FROM customer AS c
WHERE EXISTS (
  SELECT 1 FROM orders AS o
  WHERE o.customer_id = c.id AND o.status = 'open'
);
~~~

NOT EXISTS is generally safer for anti-join intent than NOT IN when the subquery can contain NULL. Validate NULL semantics before changing one form to another. Correlated subqueries are not inherently slow: the planner can decorrelate some forms, and a selective indexed lookup can be ideal. Compare actual loops and cost.

A CTE improves readability and can define a reusable result, but materialization can block predicate pushdown and consume memory/temp files. In PostgreSQL 12+, a side-effect-free non-recursive CTE referenced once is commonly eligible for inlining; multiple references and explicit MATERIALIZED/NOT MATERIALIZED change trade-offs. Do not use a CTE as an assumed optimization fence without checking the target version and plan.

Use LATERAL when each row on the left supplies values to a right-side subquery, such as top-N children per parent:

~~~sql
SELECT c.id, recent.id, recent.created_at
FROM customer AS c
LEFT JOIN LATERAL (
  SELECT o.id, o.created_at
  FROM orders AS o
  WHERE o.customer_id = c.id
  ORDER BY o.created_at DESC, o.id DESC
  LIMIT 3
) AS recent ON true;
~~~

An index beginning with customer_id and continuing with the requested ordering can make this efficient. It still performs per-parent work; compare against set-based/window alternatives for large parent sets.

## Aggregates and windows

Push grouping and filtering into SQL when this avoids transferring and reprocessing large row sets in the application. Use GROUP BY for grouped results; use window functions when each output row must retain row-level detail alongside a partitioned rank/sum. Window sorting and frame size can dominate memory and time; specify a deterministic ORDER BY and a frame that matches the intended semantics.

UNION removes duplicates and typically costs more than UNION ALL. Use UNION ALL only when duplicate preservation is correct. COUNT(DISTINCT ...), wide GROUP BY keys, and skewed aggregates can require large hash/sort state; inspect spills and cardinality estimates.

## Pagination and result bounds

Offset pagination is appropriate when users need arbitrary page numbers over modest result sets. Cost can grow with the offset because skipped rows still have to be found. For deep feeds, use keyset pagination with a stable unique ordering:

~~~sql
SELECT id, created_at, title
FROM post
WHERE (created_at, id) < ($1, $2)
ORDER BY created_at DESC, id DESC
LIMIT $3;
~~~

The index should align with equality filters and ordering. Include a unique tie-breaker to avoid omissions/duplicates among equal sort keys. Cursor pagination does not itself promise a consistent snapshot while rows change; define the API's consistency contract. Always bound page size and nested relation sizes.

## Bulk writes and returning data

For moderate bulk insert operations, multi-row INSERT reduces protocol round trips. PostgreSQL COPY is generally the throughput path for large ingestion, but application validation, defaults, triggers, conflict handling, and error semantics may differ. Stage and validate before merging if all-or-nothing behavior is needed.

Use UPDATE/DELETE predicates over sets rather than a per-row client loop when semantics allow. Batch very large writes by a stable key to bound locks, WAL, replication lag, dead tuples, and transaction duration. INSERT ... ON CONFLICT provides atomic conflict handling; define the unique constraint that identifies conflict and avoid treating it as a general-purpose lock. RETURNING avoids follow-up reads, but returning huge rows adds server and network work; return only needed columns.

## Prepared statements and plan reuse

Prepared statements reduce repeated parse/planning work, but a generic plan can be poor for skewed parameter values while a custom plan can cost more to plan. PostgreSQL can choose between custom and generic plans; proxy mode, server version, driver, and statement lifetime affect behavior. Use EXPLAIN EXECUTE or application-level plan evidence where available. Do not force a plan mode globally based on one query.

## JSONB, text search, and materialized results

Use relational columns for stable attributes that need constraints, joins, ordering, or selective filtering. JSONB fits flexible attributes with known operators, but every indexed path adds storage and write cost. Match GIN/operator class/expression to the actual operators (@>, key existence, JSONPath); a GIN index is not a generic accelerator for all JSON queries.

PostgreSQL full-text search uses tsvector/tsquery and typically a GIN index on the exact configuration/expression. Language configuration and ranking are part of correctness. For phrase/proximity or substring semantics, choose operators and indexes accordingly; full-text search is not equivalent to LIKE '%term%'.

Materialized views can shift repeated aggregate work to refresh time. They introduce staleness, refresh cost, storage, and operational scheduling. Concurrent refresh requires a qualifying unique index and still performs work; measure refresh duration and freshness against the user contract.

## Query rewrite checklist

Before adopting a rewrite, confirm identical behavior for NULLs, duplicates, ties, timezones, collations, numeric overflow/rounding, tenant filters, RLS role, transaction snapshot, and error behavior. Then compare rows, bytes, plan, query count, planning/execution time, and concurrent write impact.
