---
name: best-practices-rls
description: Apply PostgreSQL Row-Level Security correctly in real systems, including policy design, threat modeling, Prisma, SQL migrations, testing, and operational verification. Use for schema, data-access, authorization, or migration work where rows need tenant or user isolation.
metadata:
  short-description: Design and verify PostgreSQL row security policies
---

# Best Practices RLS

Use this skill when a task creates, changes, reviews, or debugs PostgreSQL Row-Level Security (RLS), Prisma models or queries affected by row isolation, authorization based on tenant/user/server ownership, or migrations that enable, disable, or alter policies. Do not add RLS merely because a table exists: first establish the real isolation boundary and the database roles that must be protected.

The primary reference is the [official PostgreSQL Row Security Policies documentation](https://www.postgresql.org/docs/current/ddl-rowsecurity.html), especially its rules about `ENABLE ROW LEVEL SECURITY`, `USING`, `WITH CHECK`, policy combination, bypass roles, grants, default deny, backups, referential-integrity checks, and race conditions. Use the version matching the project's PostgreSQL server when behavior differs.

## What RLS is and is not

RLS is a PostgreSQL database enforcement layer that restricts, per role, which rows can be selected or changed by ordinary SQL commands. It is evaluated by PostgreSQL, below the application query, so a missed `WHERE tenant_id = ...` in application code cannot expose rows when the database policy is correctly active and the connection role is subject to RLS.

RLS is not authentication, a replacement for SQL privileges, a substitute for backend authorization, a column-security system, or proof that a user may perform a business operation. Keep `GRANT`/`REVOKE`, application authorization, input validation, and domain invariants. RLS normally applies to `SELECT`, `INSERT`, `UPDATE`, and `DELETE`; operations such as `TRUNCATE` and `REFERENCES` are not protected by row policies.

When RLS is enabled, normal access must be allowed by a matching policy. If no applicable policy exists, PostgreSQL uses default deny. This is safer than an accidental allow, but it can break jobs, migrations, admin tools, backups, and tests unless those paths are intentionally designed and verified.

## Core mechanics

- `ALTER TABLE schema.table ENABLE ROW LEVEL SECURITY` activates RLS for the table.
- `CREATE POLICY name ON table` defines a Boolean row predicate and optionally a command (`SELECT`, `INSERT`, `UPDATE`, `DELETE`, or `ALL`) and role.
- `USING (predicate)` filters rows that may be seen or targeted by `SELECT`, `UPDATE`, and `DELETE`. It also determines which existing rows an `UPDATE` may target.
- `WITH CHECK (predicate)` validates the new row produced by `INSERT` or `UPDATE`. Do not assume a `USING` predicate expresses every invariant for new values; write `WITH CHECK` explicitly when creation and mutation rules differ.
- If `WITH CHECK` is omitted, PostgreSQL may derive it from `USING` for the applicable policy. Prefer explicit expressions in security-critical policies so the intended contract is obvious.
- Multiple permissive policies, the default policy type, combine with `OR`. A single broad policy such as `USING (true)` can therefore defeat a narrower policy for the same command.
- Restrictive policies (`AS RESTRICTIVE`) combine with `AND`, but still require at least one applicable permissive policy. Use them for additional mandatory constraints, not as a way to compensate for unclear policy ownership.
- Policies are evaluated with the privileges of the querying role. Use a carefully designed `SECURITY DEFINER` function only when a policy must read protected authorization data, and lock down its owner, `search_path`, inputs, and grants.
- Table owners normally bypass RLS. Superusers and roles with `BYPASSRLS` always bypass it. Use `FORCE ROW LEVEL SECURITY` only when the owner must also be subject to the policy, and verify migration/admin behavior before applying it.
- RLS does not remove the need for table/column privileges. A role needs both SQL privileges and a policy that permits the row operation.
- Referential-integrity checks can bypass row security and may create information leaks through constraints. Consider this when protected rows are referenced by tables visible to other roles.

## Designing policies that actually protect data

Start with a written matrix before SQL:

| Actor | Table | Operation | Allowed row predicate | Allowed new values | Sensitive columns |
| --- | --- | --- | --- | --- | --- |
| tenant member | orders | read | `tenant_id = request_tenant()` | none | payment data excluded |
| tenant member | orders | insert | own tenant | `tenant_id = request_tenant()` and valid state | server-owned fields fixed |
| tenant member | orders | update | own tenant and editable state | same tenant and allowed transition | status/price protected |
| tenant admin | orders | delete | own tenant, explicit business rule | n/a | audit required |

Adapt the matrix to actual roles and data. Do not use `current_user` as an application user identifier unless the application really assigns one database role per user. In pooled application connections, prefer a transaction-local, server-set session value such as a validated tenant/user ID, and make the policy function read it safely.

Example pattern using a transaction-local custom setting:

```sql
CREATE FUNCTION app.current_tenant_id() RETURNS uuid
LANGUAGE sql STABLE AS $$
  SELECT NULLIF(current_setting('app.tenant_id', true), '')::uuid
$$;

ALTER TABLE commerce.orders ENABLE ROW LEVEL SECURITY;

CREATE POLICY orders_read ON commerce.orders
  FOR SELECT TO app_user
  USING (tenant_id = app.current_tenant_id());

CREATE POLICY orders_insert ON commerce.orders
  FOR INSERT TO app_user
  WITH CHECK (tenant_id = app.current_tenant_id());

CREATE POLICY orders_update ON commerce.orders
  FOR UPDATE TO app_user
  USING (tenant_id = app.current_tenant_id())
  WITH CHECK (tenant_id = app.current_tenant_id());
```

Set the value only after authentication and authorization, inside the same transaction as the protected queries:

```sql
SELECT set_config('app.tenant_id', $1, true); -- true means transaction-local
```

The application must never let a client choose a tenant ID and then blindly place it in the database context. Derive it from the authenticated identity and a verified membership check. Clear or replace the context for every transaction; do not rely on a pooled connection retaining a safe value.

Strong policy practices:

- Enable RLS and create policies in the same migration unit. Do not leave a protected table enabled with a temporary broad allow policy.
- Scope policies to explicit database roles where possible; avoid `PUBLIC` for sensitive tables.
- Include both read/target predicates and new-row predicates. Prevent tenant escape through `INSERT`, foreign-key changes, or `UPDATE tenant_id`.
- Treat ownership columns as immutable from ordinary application roles, or use a `WITH CHECK` predicate that prevents changing them.
- Protect state transitions and server-owned values separately from row ownership. RLS should not be the only check for pricing, payment confirmation, fulfillment, approval, or other domain invariants.
- Avoid a permissive `FOR ALL USING (true)` for convenience. If a service truly needs unrestricted access, give it an explicitly named role and test its bypass behavior rather than weakening customer policies.
- Keep predicates simple and index the columns used to filter rows, commonly `(tenant_id)`, `(owner_id)`, or the membership lookup key. Measure query plans; RLS predicates affect every matching query.
- Prefer predicates based on the current row for performance and clarity. If a policy queries other tables, analyze locking, race conditions, recursive RLS, permissions, and possible covert channels.
- Do not assume “zero rows updated” proves authorization behavior is safe. Test both silent filtering and explicit `WITH CHECK` violations, and define the API response semantics intentionally.

## Real policy patterns

### Tenant isolation

Every tenant-owned table carries a non-null tenant key, and every operation checks the authenticated transaction context. Foreign keys and application services must also prevent changing the tenant key to an unrelated tenant.

### User-owned records

Use `owner_id = app.current_user_id()` for visibility and modification, with an explicit `WITH CHECK` that preserves the owner. Test ID substitution from another user for `SELECT`, `UPDATE`, and `DELETE`.

### Membership-based access

When access depends on a membership table, use a narrowly scoped function or subquery. Ensure the membership data is itself protected, prevent recursive policy evaluation, and examine concurrent membership changes for race conditions. For high-risk transitions, coordinate locks or use a security-definer function with a carefully defined transaction contract.

### Public read, restricted write

A public read policy may use `USING (published_at IS NOT NULL)` while writes use an explicit owner/admin predicate and `WITH CHECK` that prevents publishing or mutating server-owned fields without permission. Never add an unrestricted write policy merely because reads are public.

### Service/admin access

Separate customer-facing roles from maintenance roles. Document which jobs intentionally bypass RLS, why they are trusted, how they are authenticated, and how access is audited. If the table owner is used by the application, RLS may not be protecting the application at all.

## Prisma and application access

Prisma schema models describe tables and columns but do not replace PostgreSQL policy definitions. Keep RLS SQL in Prisma migrations or another explicit SQL migration mechanism; do not pretend `@@map`, middleware, or a Prisma `where` clause is database-enforced isolation.

For a Prisma project:

1. Inspect the datasource, PostgreSQL version, migration workflow, connection pooling, transaction boundaries, and the actual runtime database role.
2. Add or change the data model with Prisma when needed, then generate a migration with the project's normal command.
3. Review the generated SQL. Edit the migration SQL to add `ALTER TABLE ... ENABLE ROW LEVEL SECURITY`, role grants, helper functions, and `CREATE POLICY` statements in a deliberate order.
4. Use quoted, schema-qualified identifiers where the project requires them. Make policies idempotent only if the migration convention requires it; do not hide failed migrations with broad exception swallowing.
5. Set request context with `prisma.$executeRaw` using parameterized values, inside the same `prisma.$transaction` that performs the protected reads/writes. Never interpolate tenant or user input into SQL.
6. Ensure the Prisma connection role is subject to RLS. A table-owner connection or `BYPASSRLS` role makes policy tests misleading.
7. Add integration tests against PostgreSQL using separate roles or a verified application role. Mocked Prisma tests cannot prove RLS enforcement.
8. Verify migration status, resulting policies, grants, effective role attributes, and behavior after a fresh database setup as well as an upgrade path.

Example migration shape:

```sql
-- CreateTable / indexes generated or reviewed from the Prisma migration
ALTER TABLE "orders" ENABLE ROW LEVEL SECURITY;

CREATE POLICY "orders_app_user_select"
  ON "orders" FOR SELECT TO app_user
  USING ("tenantId" = app.current_tenant_id());

CREATE POLICY "orders_app_user_insert"
  ON "orders" FOR INSERT TO app_user
  WITH CHECK ("tenantId" = app.current_tenant_id());

CREATE POLICY "orders_app_user_update"
  ON "orders" FOR UPDATE TO app_user
  USING ("tenantId" = app.current_tenant_id())
  WITH CHECK ("tenantId" = app.current_tenant_id());
```

Do not use Prisma middleware as the only defense: it can be bypassed by raw SQL, another code path, a job, a future developer, or a misconfigured service. Conversely, do not assume RLS handles domain rules that are not row visibility or row mutation constraints.

## Migration and operational safety

- Review the migration SQL before applying it. Confirm the table, schema, role, policy command, predicate, and `WITH CHECK` target.
- Inventory real data before changing ownership columns, enabling `FORCE ROW LEVEL SECURITY`, or changing policies on populated tables.
- Consider deployment order: helper functions and roles must exist before policies; application code must set context before protected queries; old code must not run against a stricter policy without preparation.
- Test backups and restore tooling. PostgreSQL's `row_security = off` is useful when a backup must fail rather than silently omit rows because RLS filtered them.
- Do not disable RLS in production as a quick fix. If an admin or migration needs unrestricted access, use an explicitly controlled role or maintenance path and record the decision.
- Avoid policy expressions that call volatile, side-effecting, or untrusted functions. Treat `SECURITY DEFINER` as privileged code requiring review.
- Document which roles bypass RLS, which operations are protected by grants versus policies, and which tables intentionally do not use RLS.

## Tests that prove protection

For each policy, test with the real PostgreSQL role and transaction context:

- tenant A cannot select, update, delete, or reference tenant B's rows through ID substitution;
- an insert with a foreign tenant ID is rejected by `WITH CHECK`;
- an update cannot move a row to another tenant or alter protected ownership fields;
- users cannot read or write restricted columns merely because they can access the row;
- unauthenticated, missing-context, malformed-context, expired-context, and stale-context requests fail closed;
- admin/service paths behave intentionally and are not accidentally available to customer roles;
- policy combinations do not become broader through permissive `OR` behavior;
- concurrent membership or role changes do not expose data through a race or covert channel;
- table owner, superuser, `BYPASSRLS`, backup, migration, and direct SQL behavior are understood and tested separately;
- a fresh migration and an upgrade migration produce the same intended protections.

Use `EXPLAIN`/query plans and representative data to detect unacceptable policy overhead. Security tests should assert both returned rows and mutation effects, not just HTTP status codes.

## Completion gate

Before finishing an RLS-related change, confirm:

1. the actual isolation boundary and protected roles are documented;
2. `GRANT` privileges and RLS policies are both intentional;
3. `ENABLE ROW LEVEL SECURITY` is present where required;
4. every operation has the correct `USING` and `WITH CHECK` semantics;
5. no owner, superuser, `BYPASSRLS`, pooled-context, or raw-SQL path silently defeats the protection;
6. Prisma migrations contain reviewed SQL and application context is transaction-local;
7. negative integration tests cover cross-tenant/user access and ownership changes;
8. migration, backup, admin, and operational behavior is verified;
9. documentation, schema, tests, and final policy names agree.

If RLS cannot safely express the required rule, do not weaken it to make the task pass. Explain the limitation and use an explicit, reviewed security-definer or application/domain authorization design with clear residual risks.
