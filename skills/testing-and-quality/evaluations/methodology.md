# Structural, tool, and behavioral evaluation

These are separate evidence classes. Passing one does not imply another passed.

## Structural checks

Check Agent Skills frontmatter and naming, file/reference existence, template completeness, script CLI/schema behavior, and that the intentional fixture probes still detect their seeded defects. These checks verify packaging, artifact integrity and supported input parsing only.

## Tool checks

Run bundled script tests with positive, negative and malformed fixtures. If testing against a live tool report, record producer version and exact schema; do not infer compatibility from a sample file with no provenance.

## Behavioral agent evaluation

Use a paired A/B protocol:

1. Select realistic tasks from the 25 scenarios and prepare identical sanitized source/report artifacts.
2. Give one agent the skill and the other no skill; keep model, tools, task wording, time budget and environment the same.
3. Randomize task order and blind reviewers to condition where practical. Do not provide expected decisions or rubric before output is locked.
4. Ask each agent for decisions, tests or findings with evidence and exact commands; do not let a structural validator substitute for executing a test against the defect fixture.
5. Score each criterion independently as met, partly met, not met, or not observable. Critical failure criteria may be pass/fail. Do not collapse outcomes into an arbitrary single quality score.
6. Report paired counts and concrete examples, sample size, evaluator agreement and uncertainty. A small sample is exploratory, not a general claim about all agents or tasks.
7. Inspect whether proposed tests actually fail against the intentional defect and pass against a correct implementation. Record false positives, irrelevant tests and side effects.
8. Change skill guidance only for a repeated, evidenced failure or a clear technical error. Repeat with held-out scenarios to reduce overfitting.

## Scenario rubric

For each scenario, review:

- Contract and assumptions identified correctly.
- Relevant risk and failure mode considered.
- Test scope fits the guarantee.
- Oracle is independent and detects plausible defect.
- Negative/forbidden side effects checked where relevant.
- Tool/version and environment limits stated.
- Validation evidence is truthful and reproducible.

Report per-criterion decisions and examples rather than an unvalidated overall percentage.
