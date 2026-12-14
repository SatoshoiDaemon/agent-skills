# Decision framework

Use this procedure for design, review, incident diagnosis, and proposed migrations. Keep decisions scoped to operations and invariants.

1. **Requirements:** record functional behavior, traffic shape, latency percentiles/deadlines, throughput, availability targets, durability, retention, security, data residency, and support constraints.
2. **Invariants:** state what must never happen in durable or external state. Examples: one settled charge per payment intent, no oversell, one current owner, monotonic version, all accepted commands eventually accounted for.
3. **Guarantees:** define consistency, availability, ordering, delivery, durability, and recovery per operation. Name the acknowledgement point and timeout ambiguity.
4. **Boundaries:** map processes, network links, stores, brokers, external providers, trust domains, ownership, and failure domains.
5. **Concurrency and effects:** identify races, cross-key transactions, side effects, repeated requests, retry layers, and event order.
6. **Alternatives:** compare the current design and a centralized transaction/monolith with distributed choices. Include measured scale and latency needs; do not use popularity or hypothetical scale as evidence.
7. **Minimum mechanisms:** select the smallest set that meets the requirement: transaction/constraint, idempotency key, outbox, partitioning, quorum, consensus, cache, queue, saga, or explicit manual recovery.
8. **Failure model:** trace process crash/restart, pause, partial network, timeout, message duplication/loss/reordering, stale replica, leader change, deployment skew, overload, and disaster recovery.
9. **Validation:** choose a model and independent oracle; add deterministic histories, real-dependency integration tests, fault injection, restore drills, capacity/load tests, and observability evidence as needed.
10. **Decision record:** document assumptions, guarantees, non-guarantees, alternatives rejected with evidence, costs, known failure modes, monitoring, recovery owner, and review triggers.

## Decision record template

Requirement and operation:
Invariant:
Success/acknowledgement point:
Consistency and ordering:
Durability, RPO, RTO:
Failure model and timing assumptions:
Boundaries and side effects:
Alternatives, including centralized:
Chosen minimum mechanisms:
Guarantees and non-guarantees:
Operational and computational cost:
Validation model, oracle, and evidence:
Recovery and reconciliation:
Unresolved assumptions / review trigger:

Avoid category errors: a broker does not make a database write atomic; a quorum intersection does not imply linearizability by itself; an expired lease does not stop a process; an idempotent HTTP retry cannot establish that a provider applied an operation unless the provider contract supports it.
