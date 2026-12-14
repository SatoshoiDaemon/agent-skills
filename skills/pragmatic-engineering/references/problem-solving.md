# Practical problem solving

Use these methods as tools for evidence-led inquiry, subordinate to the three pillars. Pick the lightest method that can answer the decision question.

## Diagnosis

- **First principles:** restate the observed behavior, required behavior, and underlying constraints without assuming a familiar explanation.
- **Hypothesis-driven troubleshooting:** list a few plausible causes, rank by evidence and cheap discriminating checks, then update the ranking after each result.
- **Differential diagnosis:** compare expected observations under competing explanations; seek a test that separates them.
- **Minimal reproduction:** reduce the failing case while preserving the behavior. Do not simplify away the relevant condition.
- **Root-cause analysis:** trace causal links far enough to explain recurrence and identify a useful intervention. Avoid treating a convenient correlation as a cause.

## Experiments and feedback

Prefer a controlled, reversible experiment when it is authorized and safer or cheaper than extended speculation. State the hypothesis, expected result, one variable to change when practical, stop condition, and rollback path. Use the smallest representative input; collect observable evidence; compare the result with the prediction; and revise or abandon the hypothesis when contradicted. For a risky operation, use staging, a dry run, a read-only check, or a limited blast radius if those actually address the risk.

Validate incrementally at the boundary where defects become visible. A test or benchmark should answer a decision question; avoid broad test suites, expensive benchmarks, or repeated runs when they cannot change the choice. A quick check is not enough when the consequence requires stronger validation.

## Existing capability discovery

Before building or requesting a new tool, inspect available functions, configuration, APIs, CLIs, native platform behavior, and project conventions. A fallback is acceptable only if it is authorized, supported, and meets the relevant correctness and security requirements. Record an interface failure as evidence about that interface, not proof that the underlying service or task is impossible.

## Stop conditions

Stop or switch hypotheses when evidence contradicts the current explanation, the same failed attempt yields no new information, or expected information value is below its cost. Continue when an unresolved cause could change the fix, hide material harm, or make the result untrustworthy. Distinguish a symptom patch from a causal fix and choose based on the objective, recurrence risk, and cost of each.
