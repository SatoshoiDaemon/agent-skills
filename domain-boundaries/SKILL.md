---
name: domain-boundaries
description: Audit and maintain a repository's real domain, application, execution, and infrastructure boundaries in DOMAINS.md, or enforce them during code changes. Use explicitly in audit, update, or enforce/edit mode; not for generic architecture redesign.
metadata:
  short-description: Audit, update, and enforce real system boundaries
---

# Domain Boundaries

This skill maintains an evidence-based contract for **who owns a responsibility, where it executes, who may invoke it, and which invariants must remain true**. It does not prescribe an ideal architecture or authorize redesign.

## Modes

Select the mode explicitly from the task:

- `audit`: inspect the repository and create or comprehensively reconstruct `DOMAINS.md`.
- `update`: compare an existing `DOMAINS.md` with the current implementation and update affected boundaries.
- `enforce` / `edit`: consult `DOMAINS.md` before an authorized code change, respect its boundaries, and update it only if the final architecture changes.

If the request does not establish a mode, ask for one when the distinction materially affects scope. Do not silently turn an `update` or `enforce` task into a repository-wide audit.

## Core principles

1. **Current implementation is the primary evidence.** Investigate code, actual consumers, configuration, schemas, migrations, tests, deployment artifacts, and relevant Git history. Documentation is evidence, not proof that behavior still exists.
2. **Ownership is behavioral, not directory-based.** A service can execute an operation without owning its domain rules. A frontend can display an operation without being its authorization boundary.
3. **Describe reality, not aspirations.** Distinguish `IMPLEMENTED`, `CONFIGURED_NOT_VERIFIED`, `PLANNED`, `HISTORICAL`, and `UNKNOWN` where operational status matters. Never infer deployment or production readiness from local build success.
4. **Do not invent capabilities or consumers.** A folder, route name, enum, comment, or historical implementation is insufficient evidence of an active capability.
5. **Keep internal contracts coherent.** Update actual internal consumers when an authorized boundary changes; do not add compatibility aliases or versioning without a confirmed need.
6. **Preserve security and data invariants.** Authentication, authorization, RLS, tenancy/guild isolation, secrets, financial confirmation, idempotency, and persisted evidence must not be weakened to simplify a boundary.
7. **Respect task scope.** Record unrelated defects or discrepancies without opportunistic refactors. Never modify infrastructure, migrations, deployment configuration, or unrelated applications merely because the audit exposed a problem.
8. **Preserve user work.** Read repository instructions, inspect worktree state before edits, and never discard uncommitted, untracked, or ignored work to complete the skill.

For contract/consumer evidence, use `ACTIVE`, `EXTERNAL_CONFIRMED`, `TEST_ONLY`, `DOCUMENTATION_ONLY`, `DEAD`, or `UNKNOWN`. For runtime status, use a separate classification; a contract can be active in code while its deployment is unverified.

## Boundary model

Investigate the following categories separately. They may overlap in a flow, but must not be conflated:

### Domains and products

- Business responsibility, invariants, rules, and owned data.
- What the domain explicitly does **not** own.
- Internal and confirmed external consumers.
- Domain-specific security and authorization decisions.

### Applications and execution surfaces

- Entry points, processes, interfaces, bots, runners, and workers.
- What each application executes versus which domain authorizes or decides the operation.
- Request/interaction lifecycle, synchronous RPC/HTTP calls, events, jobs, queues, and retries.
- Which state is local, persisted, or shared; which component owns scheduling and side effects.

### Identity, data, and supporting infrastructure

- Identity provider, token/session issuer, claims, verification, and downstream authorization ownership.
- Database/schema/table ownership; migrations, runtime roles, RLS, privileged functions, and service access.
- Infrastructure services, SDKs, observability, deployment boundaries, and external providers.
- Which systems are authoritative versus administrative, observational, or convenience interfaces.

### Cross-boundary contracts

For material interactions, record:

- caller/producer and callee/consumer;
- contract or event and its source of truth;
- authority to validate, authorize, and persist;
- error, retry, and idempotency ownership when relevant;
- security/trust boundary and data classification;
- evidence paths and whether runtime behavior has been verified.

Avoid exhaustively documenting trivial imports or every route. Focus on boundaries whose confusion could cause incorrect ownership, security errors, duplicated logic, or broken integration.

## `audit` mode

1. Read repository-local agent instructions and the existing `DOMAINS.md`, if any.
2. Inspect top-level applications, packages, composition roots, configuration, and real entry points.
3. Trace representative cross-application flows from caller to authoritative decision and side effect.
4. Inspect schemas, migrations, runtime roles, authentication, authorization, RLS, queues, jobs, and persistence ownership where applicable.
5. Inspect tests, consumers, deployment manifests, operational scripts, and relevant Git history to resolve ambiguity.
6. Create or reconstruct `DOMAINS.md` using repository-specific evidence. Preserve valid boundaries and decisions; do not replace them with a speculative design.
7. Check directly related current-state documentation for contradictions. Update only documents within scope; otherwise report discrepancies.

`DOMAINS.md` should include, adapted to the repository:

1. Scope, date or revision basis, evidence method, and status legend.
2. System map separating **domains/products**, **applications/executors**, and **identity/data/infrastructure**.
3. Detailed boundaries for each real domain and material application: purpose, owns, does not own, entry points, consumers, authoritative decisions, persistence, integrations, trust/authorization boundaries, invariants, and evidence paths.
4. Execution and communication map for material cross-service workflows, including control handoffs.
5. Data/schema ownership and rules for migrations, RLS, privileged roles, and persisted artifacts.
6. Internal versus confirmed external contracts, including `TEST_ONLY`, `DOCUMENTATION_ONLY`, `DEAD`, and `UNKNOWN` cases where relevant.
7. Forbidden dependencies, misleading names, duplication hazards, and cross-boundary anti-patterns supported by evidence.
8. Implemented versus configured-but-unverified versus planned/historical capabilities when relevant.
9. Open questions with the precise evidence needed to resolve them.
10. Maintenance triggers and safe rules for changing boundaries.

Use repository-relative paths and line references when useful. Prefer actual identifiers from the implementation over generic architectural labels.

## `update` mode

1. Read `DOMAINS.md` in full and identify the requested or recently changed areas.
2. Reinspect affected entry points, contracts, consumers, data ownership, tests, and configuration.
3. Trace changes in domain authority, execution responsibility, identity, persistence, integration, deployment topology, and security invariants.
4. Edit only sections that are stale or materially incomplete. Preserve valid decisions and useful detail.
5. Update cross-service flow diagrams and related tables only when the underlying boundary changed.
6. Record unresolved contradictions without changing code unless the task explicitly authorizes code changes.

A handler refactor or file move that preserves ownership does not automatically require a `DOMAINS.md` change. New services, moved authority, altered trust boundaries, changed runtime roles, removed contracts, or new cross-service flows usually do.

## `enforce` / `edit` mode

Before editing code:

1. Read the relevant repository instructions and `DOMAINS.md` in full.
2. Identify affected domains, applications, data owners, callers, consumers, trust boundaries, and invariants.
3. Check whether the proposed implementation respects the documented authority and execution model.
4. If the document disagrees with actual code, investigate. Do not treat either as automatically correct.
5. Implement only the authorized change, updating real internal consumers and tests coherently.
6. Remove obsolete internal contracts when appropriate rather than adding unsupported aliases or compatibility layers.
7. Update `DOMAINS.md` only when the final responsibility, contract, data ownership, or cross-service boundary materially changes.

Enforcement rules:

- Never relocate domain authority into a frontend, runner, worker, or product merely because it is convenient to execute there.
- Never infer ownership from an import path, process name, database table location, or UI navigation item alone.
- Never conflate authentication/token issuance with authorization for a specific domain operation.
- Never treat observability or administration services as the authoritative source of business decisions unless evidence shows they are.
- Never introduce a cross-domain dependency or privilege grant merely to make a test, build, or deployment gate pass.
- Treat `UNKNOWN` as a question to investigate, not as permission to invent or preserve behavior.
- If an explicitly requested change alters a boundary, document the new final state and validate affected consumers and invariants.

If `DOMAINS.md` is missing, report that enforcement cannot use a documented contract. Create it through `audit` only if that work is authorized; otherwise investigate the minimum necessary boundaries and state the limitation.

## Validation and completion

For `audit` and `update`:

- Confirm `DOMAINS.md` exists, is readable, repository-specific, and has no unresolved placeholders.
- Cross-check material claims against implementation evidence.
- Distinguish code-level validity from successful deployment or end-to-end verification.
- Confirm unrelated files and user work were preserved.

For `enforce` / `edit`:

- Validate affected contracts, consumers, tests, security/data invariants, and relevant documentation.
- Do not claim tests, migrations, deployments, or runtime checks were completed unless actually executed.

Report concisely: mode, boundaries reviewed, changes made, evidence, validations, unresolved questions, and any out-of-scope issues discovered.

This skill does not independently authorize commits, pushes, merges, migrations, deployments, destructive actions, or external messages. Follow repository instructions and the user's actual task scope.
