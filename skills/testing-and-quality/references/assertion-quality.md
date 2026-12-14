# Test anatomy and assertion quality

## Anatomy

A test has setup, preconditions, stimulus, a test oracle, assertions, postconditions, and cleanup. Arrange-Act-Assert and Given-When-Then are readability patterns for the same shape:

1. Establish only the data, identity, state and dependencies needed.
2. State or encode important preconditions.
3. Perform one meaningful stimulus, with async work awaited.
4. Compare observable behavior against an independently derived oracle.
5. Check required effects and the absence of forbidden effects.
6. Verify isolation and cleanup.

The expected value should come from the contract, requirement, independent reference model, or invariant. Computing expected output with the same algorithm or implementation path as production can make a test self-confirming.

## Choose the oracle

- Return value or response: assert the semantic fields, status, headers and schema that form the contract.
- State transition: read through the public boundary or authoritative store after the operation.
- Side effect: inspect a durable event, persisted record, file, message, or explicitly required interaction.
- Rejection: assert error category and relevant details; also assert no forbidden state, event, charge or disclosure.
- Collection: verify membership, uniqueness, ordering and cardinality only when those guarantees matter.
- Numerical result: define units, rounding rules, precision and tolerance from the domain. Do not use an arbitrary epsilon.
- Time-dependent behavior: control the clock and assert the documented boundary, expiry or schedule.
- Async behavior: await the operation and synchronize on observable completion. A timeout is a safety limit, not the expected outcome.

Mocks can be a valid oracle for a required boundary interaction, such as asserting that one idempotent command is sent with a stable key. They are weak when they only check call count or exact internal call order while omitting the user-visible result.

## Assertion strength

Prefer assertions that distinguish the correct result from plausible wrong results. A useful review question is: “If I changed this implementation in a likely faulty way, which assertion would fail?”

Weak:

~~~ts
const result = await createOrder(input);
expect(result).toBeTruthy();
~~~

Stronger when the contract requires a persisted order:

~~~ts
const result = await createOrder(input);
expect(result).toMatchObject({ status: "accepted", total: 1250 });
expect(await repository.findById(result.id)).toMatchObject({
  customerId: input.customerId,
  status: "accepted",
});
~~~

The example is illustrative. Do not assert fields that are not part of the guarantee, and do not derive the expected total by calling production pricing logic from the test.

## Common false confidence

| Symptom | Why it can pass with a defect | Correction |
|---|---|---|
| Code runs, no assertion | Any output or state can be wrong. | Assert a relevant outcome or side effect. |
| “No exception” only | Incorrect values and forbidden writes remain unobserved. | Assert result, persisted state and failure semantics. |
| Truthiness only | Wrong non-empty response satisfies it. | Check exact contract fields and relevant invariants. |
| Expected value computed by SUT | Both sides share the defect. | Use an independently specified constant, oracle, model or relation. |
| Mock makes every branch return success | Test outcome is preordained. | Make the real policy execute; mock only an external boundary. |
| Assertion checks an internal helper call | Refactors break tests without changing behavior; logic can still be wrong. | Assert the externally meaningful result. Retain interaction checks only for required effects. |
| Snapshot of a whole response/tree | Large irrelevant changes obscure semantic regressions, or accepted snapshots normalize a bug. | Assert critical fields directly; keep narrow snapshots for stable, reviewable presentation. |
| Error status only | A forbidden write may happen before the error response. | Read back state and event log; assert no mutation. |
| Broad matcher | Missing or wrong values can satisfy a partial assertion. | Assert exactness for contract-critical fields and explicit allowed extras. |
| Many assertions in one scenario | Failure can obscure which rule is protected; assertions may be unrelated. | Split when behavior is independent; group when one invariant needs multiple observations. |

## Tautological-test review

A test is tautological when its setup or oracle guarantees the asserted result regardless of whether the behavior under test is correct. Look for:

- A test re-implements the same expression or branch logic.
- Fixtures hard-code the expected response into a mock and then assert the returned mock value.
- A mock replaces the system under test or the decision being tested.
- A snapshot was captured from a known-bad result and is treated as specification.
- The assertion only checks that the same object is returned or that a call happened, without validating its contract.
- The test setup bypasses the public path where validation, mapping, authorization or persistence should occur.

Repair by starting from an external requirement or invariant, exercising the public behavior, and checking an outcome through an independent observation. If no independent oracle is available, say so and add a second form of evidence, such as contract verification, property relation, review, or a real-dependency test.

## Failure assertions

Test rejected promises with the runner's rejection matcher or an awaited try/catch that proves the error occurred. Ensure the test fails if the operation succeeds. Assert stable error type/code and user-facing contract where promised; avoid brittle full stack traces and implementation-specific message wording. Include cleanup in a finally block or runner lifecycle hook so failed assertions do not contaminate later cases.
