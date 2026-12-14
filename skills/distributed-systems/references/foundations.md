# Foundations and failure models

## Model the system before the protocol

A distributed computation consists of independently executing processes that exchange messages over channels. A useful model states which process state is volatile or durable, what a message can do, how time is observed, how membership changes, and which faults are in scope. A proof is conditional on those assumptions; an implementation may add failure modes the proof excludes.

Three timing models matter:

- **Synchronous:** known upper bounds exist for process steps and message delivery. Timeouts can distinguish a late response from a failed process only under those bounds.
- **Asynchronous:** there is no known upper bound on process speed or message delay. A silent peer may be slow, paused, partitioned, or dead; a timeout is suspicion, not proof.
- **Partially synchronous:** bounds exist eventually, or hold with unknown bounds. Many practical consensus protocols preserve safety without timing assumptions and make progress once communication and processing are timely enough.

Name the fault model explicitly:

- **Crash-stop:** a process stops and never resumes.
- **Crash-recovery:** it may restart; volatile memory is lost and durable state may survive. Recovery must define persisted terms, logs, sequence numbers, and deduplication state.
- **Omission:** a process or channel may omit receives or sends; loss, overload, and failed acknowledgements can create ambiguous outcomes.
- **Byzantine:** a process may send arbitrary or conflicting messages. Crash-tolerant consensus and ordinary quorum arithmetic do not provide Byzantine tolerance.
- **Timing and partition faults:** pauses, long tails, clock error, and one-way or bidirectional network cuts can make a live process unreachable.

The “fallacies of distributed computing” are useful prompts: the network is not reliable, latency is not zero, bandwidth is finite, topology changes, trust is not uniform, and transport does not make messages free or exactly-once. Treat them as questions to test, not as a substitute for a concrete model.

## Safety, liveness, and state

**Safety** says something bad never happens: no two owners commit conflicting writes, a balance never becomes negative, or a read never returns a value that could not have been committed. **Liveness** says something good eventually happens under stated fairness and availability assumptions: a request eventually completes or a chosen value is learned. Safety can hold during an indefinite partition while progress stops.

Write invariants over committed, externally visible state. Specify progress assumptions separately: fair scheduling, a reachable majority, a functioning dependency, or eventual message delivery. “Available” must describe which request returns what response within which time bound; it does not mean every replica can accept every write.

A replicated state machine (RSM) orders commands in a replicated log. If every replica starts from equivalent durable state and applies the same deterministic transition function to the same command sequence, its states and outputs agree. Wall-clock reads, random values, local filesystem state, and external calls inside that transition break determinism unless their outcomes are ordered as input. Consensus orders the log; it does not make an incorrect command safe.

## Impossibility results and trade-offs

- **FLP:** in a fully asynchronous message-passing model with even one crash failure, no deterministic consensus protocol guarantees termination in every execution. It does not say that practical systems never decide. Randomization, failure detectors, or eventual timing assumptions can provide probabilistic or conditional progress while retaining safety.
- **CAP:** the Gilbert–Lynch result formalizes a conflict for atomic/linearizable operations in an asynchronous network during a partition: a service cannot both return a response to every request (availability in the theorem's sense) and preserve the strong consistency condition. It is not “choose any two at all times,” and it does not say partitions are required by every architecture. A design can reject, block, or serve weaker data on the affected operation.
- **PACELC:** Abadi's design framing adds the normal-operation trade-off: if a partition, choose between availability and consistency; else, choose between latency and consistency. It is a comparison lens, not a theorem classifying an entire product independent of operation and configuration.

Do not collapse **consistency, availability, durability, and fault tolerance** into one property. A committed write may be consistent but not replicated durably across a region; a highly available read may be stale; a durable queue may be unavailable while partitioned. State the exact operation, failure, acknowledgement point, and recovery guarantee.

## Applicability checks

Before invoking a theorem or pattern, record its object semantics, network model, fault type/count, synchrony, timing source, membership assumptions, and meaning of a successful response. If the production system differs, explain the gap. See verification.md for modeling and evidence limits.
