# Mutation testing

Mutation testing asks whether tests distinguish the current program from selected nearby incorrect variants. StrykerJS is the preferred JS/TS example in this skill; PIT and mutmut are cross-ecosystem references. Mutation score is evidence about the selected mutators, files, tests, environment and scoring formula only.

## Mutation operators

Common operators include arithmetic replacement (+ with -, * with /), relational boundary changes (>= with >), Boolean replacement, logical operator changes (&& with ||), condition removal, constant/return replacement, statement removal, optional-chain/null behavior changes, and selected literal or block mutations. Exact operators vary by tool, language and release.

An operator approximates a fault model; it does not enumerate all defects. A surviving variant may be equivalent for all valid inputs, intentionally irrelevant, unreachable, uncovered, inadequately asserted, or affected by a tool limitation.

## States and denominators

Review per-mutant status, mutated source, covering test, test outcome and report details. Typical states include:

- Killed: at least one relevant test failed because of the mutation.
- Survived: tests completed without detecting the changed behavior.
- No coverage / uncovered: no test reached the mutated location.
- Timeout: execution exceeded the tool's limit; it may signal an infinite loop, a slow test, or an unsuitable timeout.
- Error / invalid: the mutation or run could not be interpreted. Diagnose separately; do not silently count it as killed.
- Pending or ignored: the report says it was not evaluated as a normal mutant. Keep it separate from score denominators and determine whether a filter, runner or policy explains it.
- Equivalent: the changed program is observably indistinguishable under the valid contract and environment. Document the reasoning; do not add a meaningless assertion.

The conventional score often divides detected mutants by all valid mutants, with tool-specific treatment of timeouts, no-coverage and errors. Some reports also calculate detected divided by covered mutants. These scores answer different questions. Preserve the raw counts and formulas; do not compare dashboards that use different denominators.

## Triage a survivor

1. Reproduce the baseline and mutant result with the exact commit, command, dependencies and environment.
2. Inspect the mutation and identify the observable contract or invariant it could violate.
3. Verify that a relevant test reaches it. If it is uncovered, classify as a behavioral or risk coverage gap before writing a test.
4. If covered, inspect the oracle: could a wrong return, lost boundary, omitted event, forbidden write or changed state still pass?
5. Add the smallest behavior-level regression case when the mutant represents an actual contract violation. Assert the result and relevant state/side effect.
6. If no valid input can distinguish it, record why it is equivalent or irrelevant and use the tool's supported exclusion or suppression with a narrow explanation.
7. If the tool emitted an error or timeout, isolate environment and tool issues before attributing the result to test weakness.

Classification labels: missing behavior, weak assertion, absent boundary, inadequate oracle, equivalent, redundant code, intentionally irrelevant, or tool limitation. Do not create a test solely to flip a score when the mutation has no meaningful behavioral difference.

## Cost control

- First keep the ordinary tests fast, deterministic and isolated.
- Mutate production files, not tests, generated output or vendor dependencies.
- Select changed and high-risk code for fast feedback; use the tool's incremental mode only after checking runner and report limitations.
- Retain periodic broader runs to detect stale incremental state or changed dependencies/configuration outside the tracked scope.
- Shard by stable file sets or mutation IDs where supported; retain reproducible result artifacts.
- Use coverage analysis to avoid running tests that cannot reach a mutant, while preserving an independent run that confirms the report's assumptions.
- Keep mutation runs off production and avoid concurrent runs that share mutable resources.

## Demonstration: why coverage is not enough

~~~ts
function isAllowed(age: number): boolean {
  return age >= 18;
}
~~~

A single test with age 42 can execute this line and pass. Mutations such as >, <, true or false may survive because the test never distinguishes the boundary or denial. Add specified cases below, at, and above the minimum, including the expected Boolean result. Do not infer that every generated mutant corresponds to a valid real-world defect.

## Limits

Equivalent mutants make a perfect score unattainable or meaningless in some code. Concurrency, nondeterminism, external services, test pollution, timeouts and test selection can produce misleading results. A score can improve while critical requirements remain untested. Combine mutation findings with behavior design, risk traceability, real dependency tests and reproducible regression evidence.

For StrykerJS incremental mode, the source notes mode availability since 6.2, but current correctness depends on the exact runner plugin's ability to report test files and locations and on what changed outside source/test files. Read the installed Stryker version's incremental limitations before trusting a reused result.
