# Test design engineering

Derive tests from a model of intended behavior, not from a tour through the source. Begin with observable outcomes and the defects that would matter. Record unresolved requirement ambiguity as a question or assumption; do not silently choose a convenient interpretation.

## Design inputs

Build the test model from:

- Functional and non-functional requirements, acceptance criteria, user journeys and operational SLOs.
- Domain rules, invariants, preconditions, postconditions, state and event models.
- Public API, persistence, message and UI contracts.
- Trust boundaries, identity/action/resource/context combinations and data classification.
- External dependencies, retry and timeout policies, failure modes and recovery guarantees.
- Historical defects, support incidents, recent changes, deployment topology and affected population.

For each candidate behavior, capture: trigger, relevant conditions, expected observable result, relevant state or side effect, prohibited side effect, risk, and oracle. Include evidence links or a requirement identifier when traceability matters.

## Techniques and selection

| Technique | Example | Useful when | Strength and limits |
|---|---|---|---|
| Equivalence partitioning | For a quantity field, valid integers, zero if allowed, negative, fractional, non-numeric, absent, and null may be distinct classes. Test a representative from each class whose behavior is specified. | Many inputs should follow the same rule. | Reduces cases systematically; a bad partition hides distinctions. Partition values by expected behavior, not by type alone. |
| Boundary value analysis | For a limit of 1–100, test 0, 1, 2, 99, 100, and 101 when both sides and inclusive semantics matter. | Ordered ranges, lengths, quotas, time windows, money and pagination limits. | Catches off-by-one errors; boundaries must come from the contract and may be multidimensional. |
| Decision tables | Define conditions: account active, risk cleared, balance sufficient. Define actions: authorize, review, decline. Make one column for each feasible decision rule and assert both response and side effects. | Combinations of business conditions determine outcomes. | Exposes missing, overlapping or contradictory rules; combinations grow exponentially, so mark infeasible or irrelevant combinations and select by risk. |
| State transition testing | For a payment state machine, test pending→authorized→captured, pending→cancelled, and invalid captured→authorized. Verify emitted actions and persistence as well as resulting state. | State, lifecycle, workflow, sessions, jobs and protocols. | Makes sequences and invalid transitions visible; state explosion requires risk-based path selection. |
| Use-case/scenario testing | Given a tenant admin and a draft invoice, when the admin publishes it, then it becomes visible to that tenant and one event is emitted. | User goals and cross-layer behavior. | Communicates behavior clearly; one happy path cannot represent all failures and variants. |
| Pairwise/combinatorial testing | Cross browser, locale, role, payment method, and feature flag with a pairwise covering array, then add known high-risk triples. | Many configuration dimensions interact. | Finds many low-order interaction faults cheaply; cannot guarantee high-order interactions. Preserve constraints and add targeted cases for dependent dimensions. |
| Cause-effect analysis | Map input conditions to output effects before simplifying into a decision table. | Dense validations, compatibility, error mapping and rules with dependent causes. | Helps identify missing causal relationships; the map is only as correct as the requirement model. |
| Risk-based testing | Rank scenarios by impact, likelihood, exposure, change size and detectability; prioritize tenant isolation, money movement and destructive operations. | Time and execution budgets are finite. | Focuses effort; do not present a qualitative ranking as a precise probability unless calibrated data supports it. |
| Error guessing | From past defects, probe duplicate submissions, Unicode, stale tokens, maximum integers, clock rollover and cleanup after partial failure. | Domain history or expert knowledge suggests failure modes. | Cheap and valuable as a supplement; incomplete and hard to reproduce without a recorded case. |
| Exploratory testing | Use a time-boxed charter such as “try to submit an invoice while changing tenant, locale, and network state,” and record actions, observations and findings. | Unknown behavior, usability, novel integration or changing requirements. | Discovers unanticipated problems; notes and environment are needed to reproduce findings. |
| Model-based testing | Define states, commands, guards, outputs and invariants; generate command sequences and compare system state with a simple reference model. | Complex workflows, protocols, storage and distributed workers. | Exercises sequences systematically; incorrect model or overly similar oracle can reproduce the same bug. |
| Metamorphic testing | If records are sorted ascending and then reversed, the result should equal descending order, for inputs with a total ordering. | A reliable expected answer is hard to compute, but relations between outputs are known. | Tests consistency; the relation must be valid for stated preconditions and ties, locale, precision or state may invalidate a naive relation. |
| Requirements-based testing | For requirement R-17, test allowed, boundary, invalid and denied cases with traceable test IDs. | Compliance, acceptance criteria and release evidence. | Shows which requirements have evidence; a mapping alone does not prove the test's oracle is effective. |
| Invariant-based testing | After any successful transfer, total debited and credited value is conserved and no account is negative. | Domain properties should hold across many states or operations. | Strong across broad inputs; assert after the operation and inspect authoritative state. |
| Negative testing | Send a valid request with a revoked identity, malformed field, duplicate idempotency key or absent resource. Assert the documented rejection and no forbidden write or event. | Rejection paths, trust boundaries and malformed data. | Finds fail-open and partial-side-effect bugs; “an error occurred” is too weak an oracle. |
| Fault injection | Fail the database after a message is published, interrupt a worker after a claim, or make a downstream call time out. Verify recovery and consistency. | Reliability, rollback, retries and cleanup. | Exercises hard-to-reach failures; isolate the environment and make the injected fault and expected invariant explicit. |

## Reducing a case space

1. List dimensions, partitions, states, transitions and constraints.
2. Remove combinations that are impossible or behaviorally equivalent only when the equivalence has evidence.
3. Keep explicit coverage for high-impact boundaries, authorization and state transitions.
4. Use pairwise or covering arrays for broad option interactions; retain known defect patterns and meaningful higher-order combinations.
5. Add sequences for order-dependent behavior. A set of isolated states cannot cover history-dependent rules.
6. Review uncovered combinations in light of impact, not only percentage.

Do not blindly cross-product all values, nor treat a small test set as proof that omitted combinations are equivalent. For multi-condition rules, a decision table can expose condition masking and requirements gaps before a reduced set is selected.

## Example: access rule

Suppose a document can be read only if the requester belongs to the document tenant, has read permission, the document is published, and the account is active. Derive a positive case and separate negative cases for tenant mismatch, missing permission, unpublished state, and inactive account. Then add targeted combinations that test policy precedence and the cases where two failures occur together. For each denied request, assert status or domain error, no document body, no audit event that reveals sensitive content, and no state mutation. Do not collapse all failures into a single “403” case if their side effects or disclosure risks differ.

## Exit evidence

A useful design artifact names requirements or assumptions, invariants, risks, chosen technique, selected cases, oracle, and intentional exclusions. It must be possible for a reviewer to explain what plausible defect each assertion would detect.
