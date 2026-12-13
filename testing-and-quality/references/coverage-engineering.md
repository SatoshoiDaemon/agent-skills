# Coverage engineering

Coverage is a family of measurements. Every report has a scope, instrumentation model, generated-file policy and denominator. Record those before interpreting a percentage.

## Measures and blind spots

| Measure | What it counts | It does not establish |
|---|---|---|
| Statement / line | Executed instrumented statements or source lines | Correct outputs, assertions, all branches, requirements or behavior |
| Function | Functions entered | Correct results, all call modes or required functions being tested |
| Branch | Instrumented outcomes such as true/false or switch arms | Every condition combination, semantically correct oracle or meaningful requirements |
| Condition | Individual Boolean terms evaluated true and false | Their independent effect on the decision; masking may remain |
| Multiple condition | Combinations of condition values | Full path behavior when loops, state, input space or external effects are large |
| Modified condition/decision coverage (MC/DC) | Each condition independently affects a decision outcome under defined criteria | Correctness outside that decision, requirements, persistence or all paths |
| Path | Executed control-flow paths | Feasibility or complete path coverage in loops/large graphs; path count can be exponential or infinite |
| Requirements / behavioral | Mapped requirements or behaviors exercised by tests | Test quality unless the mapping and oracle are reviewed |
| State / transition | Modeled states or transitions visited | All sequences or invalid transitions unless criteria include them |
| Contract / error-path / security-boundary / risk | Contract clauses, failure behaviors or risks tested | A complete contract, threat model, or risk inventory |
| Mutation | Mutated behaviors detected by the suite under a particular operator set | All possible defects, all real failures, or equivalent mutants being distinguishable |

Line and branch percentages are tool-defined. For example, a compound expression may be instrumented differently across language transforms or tools. Verify what the selected tool calls a branch, condition, or statement.

## A 100% line coverage example with an unprotected branch

~~~ts
function shippingFee(total: number, expedited: boolean): number {
  if (total >= 100) return 0;
  if (expedited) return 20;
  return 8;
}

test("free shipping at the minimum", () => {
  expect(shippingFee(100, false)).toBe(0);
});
~~~

This test executes every source line and therefore may report 100% line coverage. It never verifies the below-minimum standard fee or the expedited fee. A boundary and decision table design yields cases for total 99/100/101 with expedited both false and true, then removes only combinations proven equivalent by the requirements.

Even 100% branch coverage can have weak assertions. A test can traverse every branch and only assert that the result is truthy. Execution evidence is not oracle evidence.

## Interpret and report responsibly

1. Identify tool, version, report format, source revision, include/exclude patterns and generated code.
2. Separate uncovered statements and branches from untested requirements, states, error paths, security boundaries and risks.
3. Inspect changed code and uncovered critical logic first; changed-code coverage is a prioritization aid, not a quality proof.
4. Trace important requirements and invariants to tests and their assertions.
5. Use mutation analysis or targeted defect injection to ask whether assertions detect plausible incorrect behavior.
6. Document justified exclusions: generated code, unreachable code with proof, vendor assets, or framework bootstrap may be excluded. Defensively reachable business branches should not be hidden from reports without a documented rationale.
7. Preserve established thresholds. Do not lower them to pass CI. If an organizational policy changes, make that a separate explicit decision with evidence.
8. Compare like with like: same tool, version, instrumentation, file set, branch semantics, denominator and source revision.

Coverage can be inflated with tests that execute code but assert nothing, broad exclusions, duplicated low-value tests, or a denominator that omits relevant modules. Check for these conditions before treating a trend as progress.

## Traceability

For critical behavior, maintain links such as requirement → invariant/contract → risk → behavior/state/transition → test identifier → oracle → latest execution evidence. Avoid claiming total coverage based on test names alone. The bundled traceability validator checks table structure only; it cannot verify the semantic truth of any row.

## Differential coverage

For pull requests, show lines or branches changed and which are untested. Review whether the changed behavior needs a test at a broader boundary even when new lines are covered. Preserve a full regression run on an appropriate cadence and when policy requires it; changed-test selection can miss dependencies, generated code and indirect effects.
