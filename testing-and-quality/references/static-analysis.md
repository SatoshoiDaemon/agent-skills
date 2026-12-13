# Static analysis and code quality

Static tools find classes of issues without executing every runtime behavior. Treat findings as evidence or candidates with tool-specific semantics, not as proof of correctness.

## Useful checks

- Type checking and compiler diagnostics for declared type contracts.
- Linting and formatter checks for local conventions and selected error-prone patterns.
- Static analyzers for taint, nullability, resource use, unsafe APIs and defect patterns.
- Dead-code and unreachable-branch analysis, with proof before exclusion.
- Dependency graph, vulnerability, license, provenance and secret scanning.
- Circular dependency and architecture-boundary checks.
- Complexity, duplication, size and maintainability metrics as review signals.

## Interpret carefully

Cyclomatic complexity counts decision structure according to a tool's definition; cognitive complexity is a heuristic; line count and duplication do not measure design quality alone. A complex but explicit authorization policy may need decision-table tests and a refactor, while a low metric does not establish correctness.

Review suppressions and false positives. Keep exclusions narrow and explain their technical rationale. Do not introduce cosmetic rewrites or hidden allowlists only to satisfy a dashboard. Pair static findings with runtime behavior tests, security review and dependency integration evidence.

## Architecture rules

Architecture tests can enforce allowed imports, package boundaries, dependency direction and module ownership. Choose rules that express stable design constraints. Avoid encoding every current file layout if refactoring should remain free to change it.
