# Coverage and mutation workflows

## Investigate insufficient coverage

**Activate when:** policy or a report shows uncovered code, changed lines, branches, requirements or risk areas.

**Inputs:** report format/tool/version, source revision, include/exclude rules, changed files, requirement map, risk.

**Read:** [coverage engineering](../coverage-engineering.md), [test design](../test-design.md); use the [behavioral coverage matrix](../../assets/templates/behavioral-coverage.md).

**Procedure:** confirm report scope/denominator; separate execution gap from requirement gap; inspect high-risk changed code and uncovered branches; derive missing cases from partitions/states/contracts; check whether tests assert meaningful outcomes; add tests where a guarantee is genuinely missing.

**Decision criteria:** generated, unreachable or infrastructure code can be excluded only with narrow documented rationale. Defensively reachable domain logic requires a risk decision, not a hidden exclusion.

**Risks:** coverage chasing, threshold reduction, exclusions that hide code or test duplication with no unique guarantee.

**Validation:** rerun the same coverage tool/configuration; inspect diff and assertions; preserve the established gate.

**Complete when:** material gaps are fixed or recorded with rationale and remaining risk; report is comparable to baseline.

## Investigate surviving mutants

**Activate when:** Stryker/PIT/mutmut or another tool reports survivors, timeouts or uncovered mutants.

**Inputs:** exact report and tool version, source/test commit, mutant location/operator/status, command and runner.

**Read:** [mutation testing](../mutation-testing.md), [assertion quality](../assertion-quality.md), [test design](../test-design.md).

**Procedure:** reproduce status; inspect mutation and contract; determine whether any valid input distinguishes it; check coverage and oracle; add targeted behavior regression only for meaningful defect; classify equivalent, irrelevant or tool issue with reasoning.

**Decision criteria:** do not create artificial tests solely to improve score. Keep raw counts and exact score denominator.

**Risks:** equivalence, timeout, concurrent resource contention, incremental state omission or test flakiness.

**Validation:** rerun mutant and relevant tests; verify no suppressed mutant is silently unreviewed.

**Complete when:** each high-risk survivor has a behavior-based action or documented disposition and limitations.
