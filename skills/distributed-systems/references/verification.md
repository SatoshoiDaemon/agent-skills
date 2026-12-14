# Verification, testing, and evidence

Start with a small state machine: variables, actions, guards, invariants, and progress assumptions. Keep the oracle independent of the implementation. Assert forbidden effects as well as successful outputs.

## Useful techniques and what they establish

- **Deterministic concurrency tests:** control scheduling with barriers, injected clocks, and seeded randomness. They reproduce selected interleavings, not all possible schedules.
- **Property-based testing:** generate inputs or command sequences and shrink counterexamples. State the property and domain; generated cases cannot exceed the model's coverage.
- **State-machine testing:** compare a system under test with a simpler reference model after each command. The model can be wrong or too similar to the implementation.
- **Model checking:** exhaustively explore a finite state space for a formal specification and bounded constants. State explosion and omitted assumptions limit the result.
- **TLA+ and PlusCal:** describe state and transitions, then check safety invariants and temporal properties with TLC or reason about them. Model the message queue, crashes, timeouts, and membership changes that matter; an unmodeled failure is outside the result.
- **Jepsen-style testing:** invoke concurrent operations, inject controlled faults, record an operation history, and check it against a stated model. Testing can find counterexamples; passing finite trials is not proof.
- **Fault injection/chaos engineering:** inject delay, loss, duplication, reordering, process death, disk failure, and partitions in an isolated, controlled environment. Chaos without a hypothesis, safety stop, and recovery oracle is noise.

## Construct failure schedules

For each critical operation, fail before and after durable commit, external effect, message publish, acknowledgement, lease expiry, leader election, and response. Include crashes and restarts, full disks, slow storage, asymmetric partitions, delayed packets, duplicate requests, reordered updates, old replicas, and rolling version skew.

Check invariants at every observed boundary; then restore connectivity and verify convergence, replay, and recovery time. A test that observes an HTTP error without inspecting durable state may miss a successful side effect followed by a lost response.

## TLA+ entry pattern

Represent state as a tuple such as db, outbox, delivered, and acked. Define Init and a Next relation as a disjunction of actions (Commit, Publish, Consume, Ack, Crash, Restart), then check Spec == Init /\ [][Next]_vars against an invariant such as “every acknowledged command has one durable effect.” Add fairness only when the deployment genuinely guarantees it. PlusCal can express process-like pseudocode and translate to TLA+ for checking. TLC explores finite values; it does not inspect the production binary.

## Local tools

The scripts in this skill are deliberately small, deterministic models. The fault simulator and queue simulator exercise finite event schedules; the history checker supports only sequential consistency and linearizability of register operations; the state-machine verifier checks a bounded DSL. Each output names its limitations. Use real database/broker/provider tests for semantics they model, and report the exact fault schedule, seed, oracle, and unresolved uncertainty.
