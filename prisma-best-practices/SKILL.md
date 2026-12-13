---
name: prisma-best-practices
description: Design, audit, optimize, and safely reform Prisma/PostgreSQL databases from product behavior, code, API contracts, schema, data, and migrations. Includes a separately gated destructive rebuild mode.
metadata:
  short-description: Design, audit, and safely reform Prisma databases
---

# Prisma best practices

Use this skill when designing a database, auditing a Prisma schema or migration history, optimizing indexes and relations, aligning persistence with an API, reforming a schema, or considering a destructive rebuild. The primary reference is the [Prisma Schema overview](https://www.prisma.io/docs/orm/v7/prisma-schema/overview); use the Prisma version actually installed by the repository instead of assuming v7 or the current documentation default.

Select the appropriate mode:

- `design`: derive a database from product behavior, code, APIs, workflows, and data ownership by asking focused product questions—not “which tables do you want?”
- `audit`: assess the current schema, data model, constraints, indexes, normalization, JSON usage, API alignment, and maintainability.
- `audit-migrations`: inspect migration history, generated SQL, drift, ordering, destructive operations, and deployability.
- `reform`: improve the schema through new forward migrations, coordinated consumer changes, and removal of dead structures.
- `destructive-rebuild`: replace the current schema from zero. This is a high-risk mode requiring inventory, explicit impact disclosure, and an extra confirmation immediately before deletion or reset.

Do not silently switch modes. A normal reform must not become a reset. A design must not mutate a real database before the resulting model and migration plan are reviewed.

## Evidence-first workflow

Before changing schema or migrations, inspect:

1. repository instructions and domain documentation;
2. Prisma version, package scripts, datasource, generators, schema location, and whether the schema is split across files;
3. API routes, request/response types, workers, jobs, services, forms, and real consumers;
4. current queries, `include`/`select` patterns, transactions, background work, and authorization/ownership rules;
5. migrations, generated SQL, migration status, database provider/version, and deployment process;
6. tests, fixtures, seed scripts, production-like data shape, and existing indexes/constraints;
7. Git history when a field or model appears legacy, removed, or semantically ambiguous.

Classify each important structure as `ACTIVE`, `EXTERNAL_CONFIRMED`, `TEST_ONLY`, `DOCUMENTATION_ONLY`, `DEAD`, or `UNKNOWN`. Do not preserve dead fields/models solely because they once existed, and do not remove populated structures without a concrete data-impact assessment.

The final model must follow the product's real concepts and ownership. A table is not justified by a UI screen, and a JSON object is not justified merely because its shape is convenient in one handler.

## `design` mode: discover the real model

Ask questions that reveal behavior and invariants, not table names. Use code and product context to turn answers into a model. Cover, as relevant:

- What are the product's primary capabilities and user journeys?
- What nouns have identity, lifecycle, ownership, or audit history?
- Which actions change state, and which states/transitions are valid?
- Who owns each record? Is ownership by user, organization, server, account, order, or another domain boundary?
- Which records are immutable, soft-deleted, append-only, versioned, or recoverable?
- Which data is shared, private, derived, cached, or authoritative?
- Which relationships are one-to-one, one-to-many, many-to-many, or time-bounded memberships?
- What must be unique, non-null, bounded, idempotent, or validated by the database?
- Which fields are needed for real reads, writes, sorting, filtering, joins, reporting, and cleanup?
- What is the expected cardinality, retention period, write/read pattern, and growth risk?
- Which API fields are public, internal, sensitive, server-owned, or provider-specific?
- Which operations require transactions, optimistic concurrency, audit events, or row-level security?
- What happens on cancellation, retry, duplicate delivery, failure, deletion, or late external events?

Produce a compact domain model before writing Prisma syntax. For each model, state its purpose, owner, lifecycle, relations, invariants, API consumers, persistence decisions, indexes, and data-retention rules. If an answer is unknown, mark it and investigate; do not invent a generic model.

## Model design principles

### Prefer relational structure over JSONB

Do not use JSON/JSONB as a default escape hatch. A value should normally be a typed scalar, enum, relation, join model, or normalized table when it is:

- queried, filtered, sorted, joined, authorized, constrained, indexed, audited, or exposed through an API;
- required to have a stable shape or lifecycle;
- owned by another domain or referenced by more than one record;
- needed for uniqueness, foreign keys, non-null rules, or efficient reporting.

JSON/JSONB is appropriate for genuinely schemaless or provider-owned payloads, rare metadata, snapshots intentionally preserved as historical evidence, or data whose structure is not worth relational enforcement. Document why each JSON field exists, its expected shape/version, retention, size bound, and whether it is trusted. Avoid storing a whole domain object in JSON merely to avoid relations.

For provider payloads or audit snapshots, separate the immutable raw/snapshot representation from the canonical fields used by product behavior. Do not make operational queries depend on opaque JSON when typed columns are required for correctness.

### Use constraints to make invalid states difficult

- Define primary keys and explicit foreign keys for real relationships.
- Use `NOT NULL` for required values; optionality should represent a real domain state.
- Add unique constraints for actual identity and idempotency keys.
- Use database enums only when the set is stable and database-level representation is valuable; use a modeled table when values are data, configurable, or need metadata.
- Use check constraints when the provider and Prisma workflow support them and the rule is truly database-level.
- Choose native types deliberately: timestamps with a documented timezone rule, decimals for money, bounded strings where appropriate, and native database types when they improve correctness.
- Preserve ownership and domain invariants in the database where possible, while keeping complex business workflows in the service/domain layer.
- Decide deletion semantics explicitly: restrict, cascade, set null, soft delete, archive, or immutable retention. Never inherit a destructive default accidentally.

### Relations and naming

Use one canonical domain vocabulary. Model relations from real ownership and cardinality, not from the shape of one query. Avoid generic models such as `Metadata`, `Data`, or `Entity` unless the domain genuinely defines them. Keep Prisma names readable and use `@map`/`@@map` only when the database contract or an existing migration requires a different physical name.

Follow repository and language conventions for Prisma field names, but keep API serialization intentional. Do not expose Prisma model names or internal fields as a public contract by accident.

## Index design

Create an index from a real query pattern, constraint, foreign-key access path, or operational need. For each index, record:

- the query or constraint it serves;
- column order and selectivity rationale;
- whether it is unique, partial, covering, or composite;
- expected write/storage cost;
- how it will be validated with representative query plans.

Prefer readable names that reveal table and columns, for example `orders_tenant_id_created_at_idx` or `users_email_key`. Do not create indexes on every field, duplicate unique indexes, or add an index solely because a column is a foreign key without checking actual access patterns. Composite index order matters: align it with the common equality/filter/order pattern. Re-check indexes after query behavior changes.

## API conformity

Compare the database model with the API contract, not only with TypeScript types:

- every persisted API resource has a clear owner and source of truth;
- API-required fields are non-null or have an explicit creation/update lifecycle;
- API identity, idempotency, pagination, filtering, sorting, and status semantics have usable database support;
- sensitive/internal/server-owned fields do not leak through broad Prisma `include` or serialized model objects;
- enum and timestamp representations are intentionally mapped;
- API actions that require atomicity can be implemented with a transaction and constraints;
- deprecating or renaming an internal field updates consumers rather than leaving dead aliases.

Never change schema to match an accidental API bug without first identifying real consumers and the intended final contract. A schema migration and an API breaking change may be coordinated internally when there is no confirmed external consumer.

## `audit` mode

Report findings by severity and evidence. Review:

- duplicated concepts, dead models, unused fields, and legacy enums;
- overused JSON/JSONB and missing relational constraints;
- nullable fields that encode ambiguous states;
- missing foreign keys, uniqueness, check constraints, or ownership boundaries;
- incorrect relation cardinality or delete behavior;
- redundant/missing/poorly ordered indexes;
- naming and schema organization inconsistencies;
- API/model mismatches and sensitive-field exposure;
- migration drift, manually altered databases, and provider-specific SQL;
- transaction, concurrency, idempotency, RLS, and authorization implications.

For each finding, include the model/field/index/migration, concrete evidence, impact, recommended final state, and whether the remedy is safe as a forward migration or requires a destructive operation. Do not rewrite the schema during a read-only audit unless the user explicitly asks to reform it.

## `audit-migrations` mode

Treat applied migrations as history. Do not edit an already applied migration to make the history look cleaner. Instead:

1. inspect migration ordering, names, SQL, checksums, and deployment assumptions;
2. run the project's migration status and schema validation commands;
3. compare the Prisma schema, migration history, and actual database structure;
4. identify drift, failed/partial migrations, unsafe locks, long table rewrites, data loss, and non-repeatable SQL;
5. create a new corrective migration when the final state needs to change;
6. test upgrade paths and a clean database path separately.

Generated SQL is a proposal to review, not an authority. Preserve hand-written SQL needed for indexes, constraints, extensions, RLS, triggers, or provider features that Prisma does not express. Document why it exists and how a fresh setup reproduces it.

## `reform` mode

A non-destructive reform is a coordinated forward change:

1. define the final model and API behavior;
2. inventory data and consumers of affected structures;
3. update Prisma schema and application consumers coherently;
4. generate a new migration with the repository's normal Prisma command;
5. review and, when necessary, edit the SQL for safe data backfill, indexes, constraints, and provider-specific behavior;
6. use expand/contract sequencing for live systems: add compatible structure, backfill/verify, switch consumers, then remove dead structure in a later migration;
7. test fresh setup, upgrade setup, rollback/forward recovery expectations, and representative queries;
8. apply migrations only when the task and repository workflow authorize it, then verify resulting structure and migration status.

Do not keep old columns, models, routes, or aliases indefinitely when all consumers are internal and the final contract no longer needs them. Do not delete data just to simplify a model; archive or migrate it when the domain requires preservation.

## `destructive-rebuild` mode and confirmation gate

This mode may drop or reset the current schema to build a new one from zero. It is allowed only when the user explicitly requests a destructive reform or explicitly confirms the exact destructive plan.

Before asking for confirmation:

- identify the exact database, schema, tables, and migration history affected;
- inventory whether real data exists and what will be lost;
- produce the proposed final schema and migration/reset plan;
- identify backups, restore path, downtime, external consumers, and irreversible consequences;
- distinguish local/test empty databases from staging or production data;
- verify that a forward migration or archive is not sufficient for the stated goal.

Then ask for an extra, direct confirmation immediately before the destructive command. The confirmation must name the target and consequence, for example: “Confirmar que o schema `staging` será apagado e recriado, removendo os dados atuais?” Do not infer confirmation from a prior request to “reformar” or “organizar”.

If confirmation is given, preserve a recoverable backup or export when feasible, record the exact final schema, apply the reset through the project's established mechanism, regenerate Prisma Client, verify migrations and structure, and run integration tests. Never use a broad destructive command against an unresolved or production target. If confirmation is absent, stop after producing the plan.

## Prisma validation and operations

Use the repository's installed Prisma version and scripts. At minimum, when relevant:

- run `prisma format` on schema files;
- run `prisma validate` and `prisma generate`;
- inspect the generated client and typecheck the consumers;
- use `prisma migrate dev`/`migrate deploy` only according to the repository workflow;
- run migration status and relevant database checks;
- inspect generated SQL and use a real PostgreSQL instance for behavior that SQLite or mocks cannot prove.

Keep datasource URLs in environment variables such as `env("DATABASE_URL")`; never hardcode credentials or database URLs in the Prisma schema. If the schema is split across multiple `.prisma` files, validate the complete configured schema rather than auditing one file in isolation. Keep comments and model documentation attached to the correct schema nodes and run the formatter after edits.

## Completion gate

Before completing any mode, verify:

- final schema is derived from product/code/API evidence;
- JSON/JSONB is used only with a documented reason and bounded shape;
- constraints, relations, deletion semantics, indexes, and ownership are intentional;
- migration history is preserved and corrective changes use new migrations;
- API consumers, Prisma client, tests, and documentation match the final model;
- fresh setup and upgrade paths were validated as applicable;
- data impact and operational risk were checked;
- destructive changes received the extra exact confirmation and no stronger action was inferred;
- no claim of applied migration, validation, or database verification is made unless it actually ran.
