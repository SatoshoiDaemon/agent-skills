# Operational workflows

These are optional patterns. Activate one only when the task calls for it; combine or shorten them when the decision is routine. The common decision loop and safety boundaries remain in `SKILL.md`.

## 1. General decision-making

- **Activate:** Two or more plausible options have material consequences.
- **Need:** Objective, success condition, current context, applicable constraints, and any evidence that distinguishes options.
- **Procedure:** Define the decision; remove infeasible options; identify the smallest viable alternatives; check assumptions that could change the choice; compare practical outcome, total cost, risk, and reversibility.
- **Decision/evidence:** Choose a feasible option with an adequate outcome and proportionate cost; cite observed facts or state assumptions. Do not optimize dimensions irrelevant to the user.
- **Risks/alternatives:** Include doing nothing, deferral, a reversible trial, or partial progress where relevant; account for inaction and sunk costs.
- **Complete when:** A defensible option has been selected and either executed and verified or the exact unmet prerequisite is reported.

## 2. Technical troubleshooting

- **Activate:** Observed behavior differs from expected behavior.
- **Need:** Error/output, environment and versions, recent changes, expected behavior, reproduction conditions, and available diagnostics.
- **Procedure:** Reproduce if feasible; form a few plausible hypotheses; select a cheap discriminating check; change one variable when practical; update hypotheses from results; trace causal links to a useful fix.
- **Decision/evidence:** Prefer a cause supported by reproducible observations; verify that the fix addresses the stated behavior and does not break relevant invariants.
- **Risks/alternatives:** Avoid destructive probes; use a minimal reproduction or read-only check first. A symptom workaround may be acceptable if the user needs immediate restoration and root cause is separately bounded.
- **Complete when:** The behavior is restored or a confirmed blocker is described with the tests performed and remaining impact.

## 3. Blocker investigation

- **Activate:** An agent is about to stop, request access, or label a task impossible.
- **Need:** Exact operation, prerequisite, error or policy, accessible resources, and already-attempted steps.
- **Procedure:** Classify the obstacle; inspect actual capability and authorization; try an authorized low-cost check; inspect alternative interfaces and partial progress; determine whether the issue is temporary or permanent.
- **Decision/evidence:** A confirmed requirement gap warrants stopping only the affected operation; naming conventions and one-tool failure do not establish impossibility.
- **Risks/alternatives:** Never bypass access controls or an explicit separation policy. Alternatives include a permitted interface, staged/partial work, or minimum user intervention.
- **Complete when:** Work proceeds under valid conditions or the report names evidence, alternatives checked, impact, remaining work, and the minimum intervention needed.

## 4. Risk assessment

- **Activate:** Consequential, exposed, hard-to-reverse, or uncertain operation.
- **Need:** Asset or people affected, operation, plausible harm mechanism, exposure, controls, recovery, and governing requirements.
- **Procedure:** Assess severity, likelihood/evidence, exposure, blast radius, detectability, reversibility, recovery, uncertainty, controls, and mitigation costs; select the smallest effective control.
- **Decision/evidence:** Match verification and safeguards to credible impact; qualitative assessment is acceptable when numeric data are unavailable.
- **Risks/alternatives:** Low probability does not dismiss catastrophic harm; residual nonzero risk does not automatically block routine work. Consider dry run, backup, staged rollout, reduced blast radius, or deferral.
- **Complete when:** Residual risk is acceptable within authorization, or an explicit unresolved condition is isolated and the affected action paused.

## 5. Architecture review

- **Activate:** A proposed system boundary, platform, abstraction, or component adds meaningful ongoing cost.
- **Need:** Current functional/nonfunctional requirements, observed workload or pain, operating model, lifecycle, and explicit future commitments.
- **Procedure:** Identify the property the design buys; separate essential and accidental complexity; compare existing/native mechanisms and incremental options; estimate implementation, operational, maintenance, migration, and exit costs.
- **Decision/evidence:** Accept added architecture when a requirement or demonstrated benefit justifies the total cost. A documented future requirement counts; imagined scale is a hypothesis.
- **Risks/alternatives:** Check that simplification has not moved coordination, security, or maintenance to another layer. Alternatives include a small seam, measurement, or staged evolution.
- **Complete when:** The recommendation ties each major component to a requirement or observed benefit and identifies its major trade-offs.

## 6. Constraint validation

- **Activate:** A restriction is inferred from a name, convention, legal/security concern, documentation, or tool behavior.
- **Need:** Claimed rule, source/authority, affected operation, jurisdiction or technical scope where relevant, and observed behavior.
- **Procedure:** Classify it as explicit policy, authorization, applicable law/contract, interface contract, technical limit, convention, or recommendation; verify applicability to the concrete operation.
- **Decision/evidence:** Enforce applicable hard constraints. Do not turn a recommendation into a prohibition or absence of a prohibition into universal legal permission.
- **Risks/alternatives:** Where interpretation is materially uncertain, consult current authoritative sources and narrow the operation; continue unaffected work. Preserve intentional permission boundaries even if a resource technically allows more.
- **Complete when:** The restriction is applied with a source and scope, or the uncertainty and minimum decision needed are stated.

## 7. Opportunity-cost analysis

- **Activate:** Proposed research, mitigation, refactor, or delay competes with other work.
- **Need:** Decision being informed, decision alternatives, resource cost, foregone work, and cost of inaction.
- **Procedure:** Ask what information can change the choice; compare the cheapest adequate investigation with expected decision benefit; include user time, tokens, compute, money, maintenance, and delay.
- **Decision/evidence:** Continue research or mitigation when expected reduction in decision error or harm is worth its cost; otherwise act with explicit uncertainty.
- **Risks/alternatives:** Do not assign invented probabilities; include catastrophic downside even when rare; separate sunk cost from future transition cost.
- **Complete when:** There is a justified stopping rule or a bounded investigation whose result can change the decision.

## 8. Documentation interpretation

- **Activate:** Docs, observed behavior, versions, or local policy appear inconsistent.
- **Need:** Relevant version/date, authoritative documentation, actual environment, observed result, and contract or policy context.
- **Procedure:** Check version and scope; distinguish specification from examples/defaults; reproduce behavior safely; compare source, runtime, and configuration.
- **Decision/evidence:** Treat runtime evidence as evidence about this environment, not automatic permission to violate a documented contract or policy; resolve the applicable layer.
- **Risks/alternatives:** Prefer official current docs; do not overfit to stale guidance or one anomalous test. Use a minimal controlled experiment when safe.
- **Complete when:** The chosen interpretation fits the applicable authority and observed facts, with unresolved conflicts recorded only if they affect the outcome.

## 9. Technology selection

- **Activate:** Choose a language, framework, service, library, or platform.
- **Need:** Functional fit, scale, reliability/security needs, environment, team/operator capability, lifecycle, and constraints.
- **Procedure:** Define must-haves; shortlist existing and familiar options; test only decision-critical fit; compare total cost, maturity evidence, migration, operations, dependency and exit risks.
- **Decision/evidence:** Select an option meeting constraints with the strongest practical fit, not the most fashionable or feature-rich option.
- **Risks/alternatives:** A dependency can reduce code and increase operational risk, or vice versa. Consider use of existing platform capability, a small prototype, or deferring a hard-to-reverse choice.
- **Complete when:** The choice and its key assumptions are clear enough to implement; remaining uncertainty has a decision-specific check or explicit acceptance.

## 10. Complexity reduction

- **Activate:** Simplification or refactoring is proposed.
- **Need:** Current design, requirement coverage, observed maintenance pain, behavior/tests, and affected consumers.
- **Procedure:** Identify accidental complexity and its cause; map behavior that must remain; find the smallest removal or structural change; validate the relevant invariants.
- **Decision/evidence:** Remove complexity only when completeness and system-wide cost improve; retain abstractions that buy demonstrable safety, changeability, or reuse.
- **Risks/alternatives:** Beware superficial line-count reduction, hidden operator work, regressions, and churn. Alternatives include local cleanup, documentation, or leaving stable code alone.
- **Complete when:** The intended cost/risk reduction is achieved and relevant behavior is verified.

## 11. Experiment design

- **Activate:** A decision-relevant uncertainty can be reduced by observation or test.
- **Need:** Hypothesis, prediction, test environment, authorization, safety boundary, cost, and rollback/stop condition.
- **Procedure:** Choose the cheapest representative test; control variables where useful; limit blast radius; define what result supports or rejects the hypothesis; collect observable output.
- **Decision/evidence:** Use the result to update confidence, not to claim more than the test establishes.
- **Risks/alternatives:** Avoid production side effects unless authorized and justified. Prefer simulation, read-only probe, dry run, or minimal reproduction when they answer the same question.
- **Complete when:** The result changes or confirms the choice, the test reaches its stop condition, or its value is lower than its remaining cost.

## 12. Decision under uncertainty

- **Activate:** Material unknowns remain and certainty is unavailable or costly.
- **Need:** Feasible options, stakes, uncertainty sources, reversible steps, downside protection, and timing cost.
- **Procedure:** Separate uncertainty about facts from uncertainty about values; identify catastrophic tails and what evidence could reduce them; choose robust or staged options where useful; set a review point if conditions may change.
- **Decision/evidence:** Decide when a choice meets the required threshold, not when every uncertainty disappears. Pause if a missing fact is an essential prerequisite or authorization.
- **Risks/alternatives:** Do not equate uncertainty with danger or confidence with safety. Consider bounded trial, defer, partial progress, or minimum clarification.
- **Complete when:** A proportionate action or pause is justified and assumptions, revisit trigger, and remaining uncertainty are communicated if material.
