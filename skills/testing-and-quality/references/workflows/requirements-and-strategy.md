# Requirements and strategy workflows

## Derive tests from requirements

**Activate when:** acceptance criteria, domain rules, public contracts or operational requirements need concrete cases.

**Inputs:** requirement source and owner, actor and context, valid/invalid input domains, invariants, states, failure outcomes, security boundary, historical defects and evidence needs.

**Read:** [test design](../test-design.md), [assertion quality](../assertion-quality.md); use [traceability template](../../assets/templates/requirements-traceability.md).

**Procedure:** clarify ambiguity; model actors, preconditions, decisions and state; partition inputs and probe boundaries; construct decision tables or state transitions; add negative, failure and security cases; select pairwise cases for constrained dimensions; state expected result, effects and forbidden effects; map each case to requirement/risk and oracle.

**Decision criteria:** the selected set covers important partitions, rules and transitions at a risk-appropriate level. Reduce combinations only when equivalence or constraints are reasoned about.

**Risks:** requirements can be incomplete, contradictory or ambiguous; tests can freeze an implementation detail; exhaustive Cartesian products can become wasteful.

**Validation:** review cases with the requirement owner; verify each oracle against an independent source; confirm tests fail for at least one plausible defect where practical.

**Complete when:** requirement gaps are recorded; chosen cases, exclusions and rationale are traceable; no unresolved assumption is disguised as a fact.

## Design a test strategy

**Activate when:** planning a feature, service, release, architecture change or quality effort across multiple test scopes.

**Inputs:** user journeys, system boundaries, architecture, dependency map, SLOs, risks, runtime matrix, CI budget, policy and environment constraints.

**Read:** [test architecture](../test-architecture.md), [quality gates](../quality-gates.md), relevant domain references; use the [strategy template](../../assets/templates/test-strategy.md).

**Procedure:** list required guarantees; map each to the lowest faithful scope; choose unit, integration, contract, acceptance, E2E, security, performance and exploratory evidence as needed; assign real versus simulated dependencies; define data isolation and reproducibility; state execution lanes and artifacts; document traceability and known gaps.

**Decision criteria:** every high-risk guarantee has a suitable oracle and owner; overlapping tests contribute distinct evidence; cost and feedback time are acceptable.

**Risks:** applying a pyramid or coverage ratio mechanically, ignoring shared infrastructure, or treating an emulator as the production dependency.

**Validation:** walk representative success, boundary, failure and denied scenarios through the proposed portfolio; verify feasibility against CI and environment capacity.

**Complete when:** scope, evidence, execution, ownership and unresolved risk are reviewable and proportionate to the change.
