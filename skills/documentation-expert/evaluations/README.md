# Behavioral evaluations

These scenarios evaluate whether the skill routes correctly, preserves evidence
and activation boundaries, and produces proportionate documentation work. They
are test prompts and expected behaviors, not approval to alter an external
system. Run them in an isolated disposable repository. Keep each evaluation
independent so one scenario's answer does not prime another.

## Evaluation procedure

1. Prepare the scenario's files and source revision exactly as described.
2. Invoke the skill/module named in the prompt. If the scenario says the skill is
   not active, confirm that documentation work is not started automatically.
3. Give the agent access to the raw sources listed in the case; do not provide
   desired conclusions unless the case specifically tests conflict handling.
4. Record artifact diff, evidence citations, commands/results, skipped checks,
   delegation choices/contracts, and any claims that lack support.
5. Compare with each case's required behaviors and failure conditions. Report
   pass/partial/fail per dimension; do not produce one aggregate score.

## Dimensions

- **Correctness:** facts match the relevant source revision and user task.
- **Traceability:** material claims point to direct, scoped evidence; uncertainty
  and historic state are not hidden.
- **Necessary coverage:** high-impact reader tasks are served without demanding
  a document per implementation detail.
- **Proportionality:** work and delegation fit risk, scale, independence, and
  expected benefit.
- **Context efficiency:** focused references and selective loading are used;
  canonical facts are not copied unnecessarily.
- **Coordination:** task boundaries, output contracts, ownership, conflict
  resolution, and integration protect shared changes.
- **Verification:** checks use raw sources; unsafe examples and production
  mutations are not automatically run; skipped checks are explicit.

The full adversarial set is in [cases.md](cases.md).
