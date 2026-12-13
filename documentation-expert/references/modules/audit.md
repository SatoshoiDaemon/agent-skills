# `audit` module

Compare current documentation with relevant code and contracts. An audit can
report only or repair findings when the request authorizes changes. Keep scope
proportional to the objective.

## Procedure

1. Read repository-local instructions and documentation conventions.
2. Inventory relevant docs, READMEs, architecture notes, ADRs, API specs,
   runbooks, generated references, examples, and links.
3. Identify audience, consumers, source owners, and the revision being audited.
4. Inspect the relevant routes, symbols, schema/migrations, config, workers,
   tests, scripts, package commands, and history. Read secrets only when
   necessary and never print their values.
5. Map claims to evidence and note conflicts. Use the categories below.
6. Report findings with document path, claim, evidence path/symbol/revision,
   impact, confidence, and next action. If edits were authorized, update the
   smallest canonical document and verify it.

## Finding categories

- `CURRENT`: matches checked evidence within stated scope.
- `STALE`: a current-state claim describes a removed route, model, command,
  config, workflow, or capability.
- `MISSING`: an important current capability or contract has no necessary
  discoverable explanation.
- `CONFLICTING`: relevant sources assert incompatible behavior or authority.
- `HISTORICAL`: intentionally retained and clearly labeled historical content.
- `UNKNOWN`: evidence is unavailable or insufficient.

Do not infer completeness from a successful grep. For every finding, show both
the documentation claim and the concrete current source. If docs contradict
tests and implementation, report the exact conflict and what owner or decision
would resolve it.

## Scope checklist

Inspect applicable areas: domain boundaries and ownership; API routes, payloads,
status/error behavior, authentication and authorization, compatibility; data
models, migrations, RLS, persistence, retention, and invariants; workflows,
state transitions, jobs, webhooks, retries and failure behavior; configuration,
secrets, deployment, observability, backup/restore and incident response; local
development, test/build/release commands; frontend/backend boundaries and
user-visible behavior.

Do not silently edit on an audit-only request. See
[evidence and source of truth](../evidence-and-source-of-truth.md) for conflict
resolution and [coverage](coverage.md) when the question is broad completeness.
