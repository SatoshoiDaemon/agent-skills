# pragmatic-engineering

An agent skill for evidence-led engineering judgment: clarify the real objective, test relevant assumptions, compare practical consequences and opportunity costs, and act proportionately without relaxing legitimate requirements or permission boundaries.

## Install and use

Copy this directory to an agent's skills directory (for Codex, `~/.codex/skills/pragmatic-engineering`). The skill follows the open Agent Skills layout and uses only Markdown and JSON resources; it has no runtime dependencies. Invoke it explicitly as `$pragmatic-engineering` where supported, or let the host discover it from its description.

## Maintain

Keep `SKILL.md` focused on the shared decision loop. Put conditional details in a referenced file, keep references one level below the skill root, and add a scenario only when it tests a decision boundary not already covered. When changing a claim, update `references/sources.md` with a source and access date; distinguish historical source material from this skill's operational interpretation. Run the Agent Skills validator after structural edits and validate `evaluations/scenarios.json` as JSON after scenario edits. Review the evaluation rubric and negative cases whenever the guidance changes.

## Contents

- `references/`: foundations, workflows, blockers, risk, problem solving, complexity, anti-patterns, cases, and sources.
- `assets/`: optional decision, blocker, and trade-off record templates.
- `evaluations/`: 30 behavioral scenarios, scoring rubric, and paired A/B evaluation method.
