# Delegation and orchestration

Use optional subagents only when the current runtime provides them. The skill
must remain fully usable without them: the coordinator can perform the same
inventory, investigation, synthesis, and checks directly.

## Decide whether to delegate

Estimate the benefit, not merely the amount of work. Consider document count,
repository size, number of domains/components, independence of questions,
evidence volume, investigation complexity, context limits, expected
verification gain, agent availability, tool/runtime cost, and coordination
overhead.

Delegate when work can be bounded and independently checked, such as researching
separate domains or auditing distinct document sets. Keep work local when a task
is trivial, strongly coupled, small enough to inspect in one pass, or has high
coordination cost. Do not create a fixed number of agents. Responsibilities
below are reusable roles, not mandatory agent slots.

## Coordinator responsibilities

The primary agent remains responsible for the integrated result. It must:

1. Interpret the authorized scope and define success.
2. Identify tasks that are genuinely independent.
3. Set responsibilities, source boundaries, and file/section ownership.
4. Assign each task with a complete contract and output format.
5. Consolidate claims against original sources.
6. Resolve conflicts and preserve material uncertainty.
7. Coordinate edits and protect other contributors' changes.
8. Recheck evidence if implementation changes during investigation.
9. Ask for independent review when expected benefit justifies its cost.
10. Validate the integrated docs, links, examples, consistency, and scope.

Do not accept a conclusion because another agent produced it. Open cited source
paths and contracts; verify high-impact claims independently.

## Safe concurrency

Parallelize read-only investigation before parallel editing. If edits are
independent and parallelism helps, assign explicit file or section ownership,
prevent overlap, and name who integrates the changes. Use isolation such as a
worktree only when it materially reduces collision risk or the runtime requires
it. Do not create branches, worktrees, or scaffolding by default.

Preserve changes made by others. Before integrating, inspect the shared diff and
resolve conflicts against current sources. Re-run affected link, terminology,
and consistency checks. If source code changed during an audit, refresh the
relevant evidence before adopting findings.

## Completion and stop rules

Stop delegation when all bounded tasks have returned usable evidence, unresolved
questions are identified, and further coordination is unlikely to change the
result. Do not launch new agents just to validate the number of agent outputs.
For a complex or critical deliverable, use a reviewer who did not write it and
has direct source access; see [independent review](independent-review.md).
