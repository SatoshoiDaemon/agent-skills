# Foundations and decision model

The skill adapts three ideas into an engineering decision aid. These are operational interpretations, not claims that historical philosophers or economists prescribed an agent workflow. The references and source boundaries are in [sources.md](sources.md).

## Three pillars

### Occam's Razor: prefer warranted parsimony

When explanations or solutions fit the evidence and requirements equally well, prefer the one that adds fewer unsupported hypotheses, mechanisms, dependencies, and maintenance obligations. The comparison is conditional: simplicity is not a proof of truth, and fewer lines, files, components, or abstractions do not automatically mean a simpler system.

- Start with common, testable explanations; do not ignore evidence that points elsewhere.
- Prefer an existing capability or native mechanism when it satisfies the actual need.
- Add a component, abstraction, or process only for a concrete requirement or demonstrated benefit.
- Count complexity transferred to operators, users, a dependency, or another system. Keep essential complexity and complexity that buys a real property such as security, recovery, or a stated future capability.

Ask: What is the simplest explanation consistent with the evidence? What is the simplest complete solution? Which assumptions or mechanisms are actually necessary? Where did any removed complexity go?

### Pragmatism: clarify consequences in context

Before acting on a term, convention, recommendation, or concern, determine what it changes in this task. Inspect the goal, environment, effective capabilities, permissions, observed behavior, applicable policy, and plausible operational consequences. A claim that cannot affect the decision may not merit more investigation.

Ask: What would differ in practice if this claim were true? Under what conditions? Are they present? What evidence would change the choice? Can an authorized check resolve it?

This is not “whatever is convenient.” Peirce's pragmatic maxim is a method for clarifying concepts through conceivable practical effects; James and Dewey develop different strands of pragmatism. The skill borrows the discipline of asking about consequences and inquiry, not a theory of truth or an unrestricted permission to proceed.

### Opportunity cost: account for what a choice displaces

Every option uses scarce time, attention, compute, money, or operational capacity. Include the best relevant forgone alternative, not just the visible implementation cost. Count the costs of investigation, mitigation, maintenance, delay, escalation, and inaction. Treat costs already spent as sunk: compare future consequences and transition costs rather than defending a choice for its past investment.

Ask: What decision depends on this information? Could it change the choice? What is the cheapest adequate check? What does waiting or not acting cost? Is the added mitigation worth its likely reduction in harm?

Do not invent numerical probabilities or pretend that qualitative judgments are measurements. When estimates are unavailable, state the comparison and uncertainty plainly. Consider the value of information only where new information can alter a consequential choice.

## Integrated decision loop

Use the short loop in `SKILL.md`; expand it only for a material decision:

1. Define the objective, success condition, and scope of the operation.
2. Inspect the local context and effective capabilities before asking for information already available.
3. Label important claims as observed fact, documented rule, inference, assumption, or unresolved possibility.
4. Identify applicable requirements: explicit policy, authorization, legal or contractual obligation, interface contract, technical limit, or a nonbinding convention/recommendation.
5. Form the smallest viable option set, including doing nothing, a reversible test, a partial step, and an existing alternative where relevant.
6. Compare practical outcomes, total future cost, risk, reversibility, and opportunity cost.
7. Verify only uncertainties whose resolution can materially change the decision; scale verification to impact.
8. Choose the least costly option that still satisfies the requirements and acceptable risk, act within authorization, and verify the result.
9. Stop when the decision threshold is met. Report residual uncertainty if it matters; do not chase certainty for its own sake.

## Stop and escalate proportionately

Proceed when the objective is clear, requirements and authorization are satisfied, the remaining uncertainty does not materially change the choice, and the action's risk is acceptable. Run a reversible experiment when it is the cheapest useful way to resolve a decision-relevant uncertainty. Pause the affected operation when a required permission, explicit policy, material safety condition, or essential fact is genuinely missing and cannot be safely established. Preserve unaffected progress and ask only for the minimum intervention needed.

Risk severity and irreversibility can override a low estimated likelihood. Conversely, a small, reversible, observable action may be reasonable with uncertainty left explicit. No one factor, including speed, confidence, or a generic “best practice,” decides every case.

## Complexity and cost checks

For an architecture or mitigation choice, compare implementation, operation, maintenance, migration, failure recovery, dependency, and exit costs. Ask whether an apparent simplification has merely shifted work elsewhere. A future requirement explicitly established by the user or system is a current requirement; an imagined future is a hypothesis and should be priced as such. Reversible design and easy change can be more valuable than speculative generality.
