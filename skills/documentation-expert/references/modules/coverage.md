# `coverage` module

Assess whether important documentable surfaces have enough discoverable,
accurate documentation for their consumers. Coverage is about material needs,
not file count, line count, or one page per symbol.

## Scope

Consider public APIs and compatibility contracts; event/protocol surfaces;
domain boundaries and critical workflows; configuration and secret ownership;
data models, invariants, migrations, retention; integrations and dependencies;
operations, recovery, security boundaries; extensibility/plugins; and accepted
architectural decisions. Include only surfaces that matter in the target
project.

## Procedure

1. Identify audiences, product boundaries, release scope, and high-impact
   workflows.
2. Inventory documentable surfaces from structured specs, routes, schemas,
   config, packages, tests, runbooks, and decisions.
3. Map each surface to a canonical document and its required reader task.
4. Classify gaps by impact, likelihood of misuse/failure, audience breadth,
   uncertainty, and maintenance cost. Separate a missing contract from an
   unclear navigation path or weak example.
5. Recommend the smallest action: no change, link/index fix, targeted section,
   reference update, new guide, or deeper investigation.

An explicit manifest improves traceability. Without one, label inferred
surface-to-document matches as heuristic. Strong coverage of low-risk internals
does not offset an undocumented critical operation. Do not require individual
docs for every function, class, or private detail.

Use `doc_tool.py coverage` for the supported JSON/OpenAPI inputs described in
[`scripts/README.md`](../../scripts/README.md). The analyzer identifies lexical
and explicit-map coverage; a human must judge whether content actually answers
the task.
