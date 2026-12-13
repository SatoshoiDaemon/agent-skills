# Relational schema and data modeling

Model constraints and access patterns together. Normalize first to represent facts and integrity clearly; denormalize only when a measured workload benefits and an explicit consistency mechanism owns the duplicate.

## Keys and constraints

Use primary keys that are stable, compact enough for all referencing indexes, and practical for application distribution. Identity columns are simple database-generated numeric keys. UUIDs ease decentralized generation but use more index space; random UUIDs can reduce B-tree locality. UUIDv7 places time information in the high bits and can improve insertion locality relative to random UUIDs, but still carries UUID size and ordering/privacy implications. Check native generation support and library correctness by target version.

Foreign keys, UNIQUE, CHECK, NOT NULL, and exclusion constraints protect invariants for every writer. They can add write/locking cost but should not be removed as a generic performance tactic. PostgreSQL does not automatically index the referencing side of a foreign key; create that index when child lookup, parent delete/update, or cascades need it.

Composite keys model natural uniqueness but widen every dependent index and client relationship. A surrogate key plus a unique natural-key constraint is sometimes easier to reference; benchmark/storage and semantic clarity decide.

## Types and time

Choose the narrowest correct type without premature micro-optimization. Use integer/bigint for exact integral quantities and NUMERIC for exact decimal money/precision; floating point is approximate. Store timestamps with an explicit UTC/timezone policy, generally timestamptz for instants. A timestamp without time zone is a wall-clock value, not an absolute instant. Convert at boundaries and define business timezone semantics.

Avoid storing formatted numbers/dates as text. Type mismatches and implicit casts can block indexes or produce wrong comparisons. Validate input range and precision.

## Relational values and JSONB

Keep frequently filtered, joined, constrained, ordered, or independently updated attributes relational. JSONB is useful for flexible, sparse attributes whose operators and update semantics are understood. It does not make a schema-free workload free: whole-value changes, TOAST, GIN maintenance, weak constraints, and unbounded documents can become costly.

Promote stable/high-value paths to columns or generated/expression indexes only when observed. Define JSON shape validation where correctness requires it. Avoid duplicating authoritative values between columns and JSON without a consistency rule.

## Tenancy, RLS, and authorization

Choose tenancy boundary (shared rows with tenant key, schema per tenant, or database per tenant) from isolation, operational scale, noisy-neighbor risk, and product requirements. A tenant identifier should be part of relevant uniqueness and access paths. Make tenant filters explicit and index common predicates with ordering. RLS is defense in depth and can change plan selectivity/security context; test as the actual runtime role. Connection/session context must be set transaction-locally when using transaction pooling.

Never optimize by moving tenant authorization into untrusted application filters. Validate cross-tenant reads/writes in integration tests for both normal and error paths.

## High-churn, soft delete, audit, append-only

Soft deletes change every live-row query and may justify a partial index; they also retain storage and constrain uniqueness semantics. Define how deleted rows are queried, restored, and purged. Audit tables and append-only event data increase retention and index costs. Use append-only patterns when immutability/history is a real requirement; define partition/archival lifecycle and payload access.

Denormalization can speed a frequent read but may create update anomalies, extra WAL, lock contention, and cache invalidation. Maintain derived data transactionally or through a documented asynchronous pipeline with reconciliation.

## Retention and high-cardinality relationships

Define retention and deletion behavior before tables become large. Large cascades can create long transactions and WAL; delete in bounded batches when acceptable. High-cardinality child collections need pagination and a supporting index, not unbounded eager loading.

Inspect data distribution and cardinality. A unique key, low-cardinality status, skewed tenant size, and correlated filters have different planner and index implications. Keep statistics representative.

## Schema review questions

1. What business invariant does each constraint protect?
2. What are the most important reads/writes and their expected cardinalities?
3. Which keys and indexes support them, and what does each cost on writes?
4. What happens at 10× data, skew, deletion, retention, and tenant imbalance?
5. Can app versions overlap safely during schema changes?
6. Are RLS, roles, and pool/session behavior correct?
