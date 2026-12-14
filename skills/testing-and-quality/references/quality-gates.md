# CI/CD quality gates

Organize checks for fast local feedback and sufficient release confidence. Use the repository's existing gates and risk policy; there is no universal pipeline or threshold.

## Gate classes

- **Required per change:** deterministic fast tests, type/build checks, lint/security checks mandated by policy, and changed-code tests with reliable dependency selection.
- **Required before merge/release:** appropriate integration and contract suites, critical E2E paths, migration compatibility, and required security checks.
- **Informational:** exploratory, mutation, benchmark or broader cross-browser evidence that is useful but not yet calibrated as a blocking policy.
- **Scheduled or risk-triggered:** full mutation suite, long soak, broad browser matrix, fuzz campaigns, full regression, load and resilience scenarios.

Classification is local. A regulated or high-risk system may make a check required earlier; a long-running test should not become informational if an explicit policy requires it.

## Pipeline design

1. Identify critical path checks and order quick, actionable failures early.
2. Use test selection only when dependency mapping is reliable; retain periodic full suites and run broader checks for risky cross-cutting changes.
3. Parallelize/shard by measured duration and stable ownership. Isolate per-worker databases, ports, files and accounts.
4. Cache dependencies without caching mutable test state or stale generated artifacts.
5. Upload raw results, traces, screenshots, logs, coverage and mutation artifacts with appropriate retention and secret redaction.
6. Gate on contract/provider compatibility, migration validation and security boundaries where applicable.
7. Run performance budgets only in controlled, representative environments; document workload and noise.
8. Make quality policy changes explicit and reviewable.

## Thresholds and exclusions

Preserve established coverage or mutation thresholds. Do not lower a threshold, suppress a quality report, or mark a check informational solely because the current change fails it. Diagnose whether the failure is product, test, environment, scope or tool. Exclusions require ownership and a technical rationale. If a threshold is intentionally changed, describe the risk, baseline, replacement evidence and approval path according to project policy.

## Monorepos

Map package ownership, dependency graph, generated code, shared libraries and affected consumers. A path-based filter can miss generated artifacts or package-level configuration. Test the changed package and downstream contracts; select broad builds using the actual graph and retain a scheduled full build/test run.
