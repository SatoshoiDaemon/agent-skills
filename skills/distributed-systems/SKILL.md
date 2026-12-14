---
name: distributed-systems
description: Design, implement, review, diagnose, and validate distributed systems. Use for replication, consistency, consensus, coordination, queues, distributed transactions, partial failures, resilience, partitioning, concurrency histories, capacity, and recovery; also use to assess whether distribution is justified.
---

# Distributed Systems Engineering

Make distributed behavior explicit and testable. Distribution is a tool for a stated requirement, not a default architecture. Prefer the smallest design that preserves the required invariants under named failures.

## Operating procedure

1. State functional requirements, latency and throughput targets, availability, durability, recovery objectives, security boundaries, and deployment constraints. Separate requirements from assumptions.
2. Write invariants in terms of durable, externally observable state. Identify what must remain safe and what must eventually make progress.
3. Name the consistency, ordering, delivery, durability, and availability guarantees required for each operation. A system-wide label such as “strong” or “exactly once” is insufficient.
4. Draw process, storage, network, ownership, and trust boundaries. Identify shared state, concurrent operations, external effects, and independent failure domains.
5. Compare a single process, one transactional database, and other centralized designs before adding replicas, queues, locks, or services.
6. Choose only mechanisms whose failure assumptions match the required invariant. Specify the owner, recovery path, operational cost, and guarantee the mechanism does not provide.
7. Trace crashes, pauses, partitions, delay, loss, duplication, reordering, stale reads, failover, and restart across each critical operation.
8. Validate with an independent state-machine oracle, real-dependency tests where semantics matter, controlled fault injection, and production evidence. A simulation is an experiment, not a proof.
9. Record guarantees, assumptions, trade-offs, known failure modes, recovery procedures, and evidence.

## Load references progressively

- Start with the [decision framework](references/decision-framework.md) for architecture choices and system reviews.
- For requirements or invariants, read [foundations](references/foundations.md) and [consistency models](references/consistency-models.md).
- For time, event order, causality, and conflict handling, read [time and ordering](references/time-and-ordering.md).
- For replicas, stale reads, failover, or quorums, read [replication](references/replication.md).
- For leader election or agreement, read [consensus](references/consensus.md) and [coordination](references/coordination.md).
- For asynchronous work, delivery, retries, or worker recovery, read [messaging](references/messaging.md) and [resilience](references/resilience.md).
- For cross-store workflows, read [distributed transactions](references/distributed-transactions.md).
- For shard placement or capacity growth, read [partitioning](references/partitioning.md).
- For service boundaries and protocols, read [communication](references/communication.md).
- Before claiming correctness or recovery, read [verification](references/verification.md).
- Search the [patterns](assets/patterns/catalog.md) and [antipatterns](assets/antipatterns/catalog.md) catalogs for conditions, limits, and validation ideas.
- Run local models from [scripts](scripts/README.md) using the [JSON fixtures](examples/README.md); the script reference documents schemas and limitations.
- Use the [evaluation scenarios](evaluations/scenarios.json) and [rubric](evaluations/README.md) to assess reasoning, not vocabulary recall.
- Use [SOURCES.md](SOURCES.md) for attributed research, official documentation, license notes, and evidence classification.

## Evidence and scope

Distinguish formal results, a paper's stated model, a vendor's documented contract, production reports, and engineering hypotheses. Verify current product behavior against the exact deployed version. Preserve cited attribution; do not reproduce protected material. Never infer production correctness, availability, or disaster recovery from a toy model or a passing finite test alone.
