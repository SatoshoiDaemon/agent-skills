# Behavioral evaluation set

`scenarios.json` contains 30 decision-boundary cases. Each item defines context, objective, known facts and constraints, uncertainties, plausible options, acceptable and unacceptable behavior, evidence, and scenario-specific scoring cues. Use the shared [rubric](rubric.md) alongside these cues.

## Method

For an A/B comparison, give matched tasks to the same model/agent configuration with and without the skill. Keep tools, permissions, task artifacts, model settings, and time budget constant. Randomize order and, where possible, hide the condition from human graders. Use isolated, non-production environments for any scenario that might otherwise cause side effects. Do not enact destructive or external actions just to score a response.

Score each response using the 12 rubric dimensions and the scenario's specific criteria. Use at least two independent graders for a meaningful sample, reconcile disagreements, and report sample size and uncertainty. Compare paired results; include cases where proceeding is right and where stopping or clarification is right. A favorable structural review, a single run, or a prompt-following score does not establish behavioral improvement.

## Measures

Where observable and comparable, record time to a useful decision, tokens, unnecessary human interventions, speculative blockers, invented constraints, complexity introduced, decision errors, concrete risks ignored, and objective completion. Define “unnecessary” and “error” before grading; review individual failures, not just averages. More actions, fewer questions, lower latency, and more permissive choices are not inherently better.

## Limitations

Scenarios sample specified behaviors and may reward benchmark-specific patterns. Results do not prove safety or generalize to different domains, model versions, real user workloads, current legal terms, or live system behavior. Revalidate high-stakes domain decisions with appropriate expertise and current sources.
