# Time, ordering, and causality

## Physical clocks are measurements

A wall clock estimates civil time and can step or slew after synchronization. A monotonic clock is suitable for elapsed-time measurements within a process or clock domain; it is not a globally comparable timestamp and typically resets across reboot. **Clock skew** is offset between clocks. **Clock drift** is the rate at which their difference changes. Network delay, scheduler pauses, oscillator error, synchronization intervals, virtualization, and leap handling bound or perturb observations.

Use monotonic time for local deadlines and elapsed durations. Use wall time for human-facing timestamps only with its uncertainty and source understood. If an algorithm relies on physical-time order, document the uncertainty bound and how it is established. Spanner's TrueTime is an engineered API that returns an interval with a bounded uncertainty, backed by clock infrastructure; it is not equivalent to reading a host clock.

## Happens-before and logical clocks

Lamport's **happens-before** relation, written a → b, is the smallest relation containing:

1. program order within one process;
2. send before the corresponding receive;
3. transitivity.

If neither a → b nor b → a, events are concurrent in this relation. A physical timestamp does not create causal evidence.

A **Lamport clock** increments on each local event and advances to max(local, received) + 1 on receive. It preserves a → b implies L(a) < L(b). The converse is false: scalar clocks cannot identify concurrency. Adding a stable process ID can define a deterministic total order, but that tie-break does not make concurrent operations causally ordered.

A **vector clock** tracks per-process logical counters. Under a fixed known membership and correct merge rules, componentwise comparison can distinguish causal precedence from concurrency. The vector grows with membership; churn, compaction, and partial replication need explicit handling.

A **hybrid logical clock (HLC)** combines a physical component with a logical counter. Implementations can keep timestamps close to wall time while preserving causal monotonicity under their specified protocol. HLCs are not an independent source of ground-truth physical order and do not remove clock uncertainty.

## Partial order, total order, and conflict resolution

Choose a partial order when causality is the semantic requirement. Choose a total order only when a single serialization is required, and identify who assigns it and how the system behaves when that authority is unreachable. Timestamp sorting alone may reorder writes under skew.

When events are concurrent, define the domain rule: reject and ask for a decision, compare-and-set against a version, merge with a CRDT, retain both values, or apply a deterministic winner rule. “Last write wins” means last by a selected timestamp/tie-break, not necessarily last in real time; it may erase a causally important update.

## Review checklist

- Which clock measures timeout, lease, expiry, ordering, and audit time?
- Can the clock jump, drift, restart, or differ across hosts?
- Is ordering causal, per key, per partition, per client, or global?
- What happens when two events are concurrent?
- What evidence establishes timestamp bounds and uncertainty?

References: [Lamport, Time, Clocks, and the Ordering of Events in a Distributed System](https://lamport.azurewebsites.net/pubs/time-clocks.pdf); [Spanner and TrueTime](https://static.googleusercontent.com/media/research.google.com/zh-CN//archive/spanner-osdi2012.pdf).
