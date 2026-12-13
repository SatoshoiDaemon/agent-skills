# Pattern catalog

Search by mechanism or use case. These are conditional designs, not prescriptions. For each use, state the specific invariant and fault assumptions. Examples are schematic and language-neutral.

## Transactional outbox

**Tags:** dual write, database, broker, event delivery

- **Problem resolved:** Prevent a committed local state change from being silently separated from its publication intent.
- **Context:** One service transaction updates a local store and must notify other components.
- **Preconditions:** Business state and outbox record share one atomic local transaction; a relay can scan or tail committed records.
- **Guarantees offered:** The local commit contains both state and durable publication intent. A recoverable relay can publish pending records at least once.
- **Guarantees not offered:** Atomic commit with the broker or downstream effects; exactly-once delivery; global order unless explicitly preserved.
- **Failure model:** Process crash before/after local commit, relay restart, broker outage, publish acknowledgement loss, duplicate publish.
- **Trade-offs:** Durable storage and recovery replace an unsafe dual write; adds schema, relay, polling/CDC, cleanup, and duplicate handling.
- **Operational cost:** Monitor oldest pending record, publish failures, relay lag, duplicate rate, storage growth, and blocked aggregates.
- **Simpler alternatives:** A single transactional system if it already owns both state and notification; synchronous call only when response coupling is required and safely idempotent.
- **Implementation example:** In one database transaction, update order status and insert event with stable ID and aggregate sequence. A relay claims rows with bounded batches, publishes, and records progress. Consumers deduplicate by event ID.
- **Known failure modes:** Relay marks sent before publish; duplicate after lost broker ack; outbox cleanup races with replay; two relays violate per-aggregate order; CDC checkpoint gap.
- **Validation strategy:** Crash before and after each commit/publish/mark step; prove the event is not lost and duplicate effects are harmless; test ordering and replay after retention.
- **References:** [AWS Prescriptive Guidance](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html); [microservices.io](https://microservices.io/patterns/data/transactional-outbox).

## Transactional inbox / idempotent consumer

**Tags:** duplicate delivery, deduplication, message processing

- **Problem resolved:** Prevent redelivery from applying the same local business effect more than once.
- **Context:** A broker may redeliver after consumer crash, timeout, rebalance, or acknowledgement loss.
- **Preconditions:** Stable message identity; dedup record and business mutation can commit in one local transaction; retention covers replay horizon.
- **Guarantees offered:** At most one committed local effect per scoped message identity while the inbox record remains durable.
- **Guarantees not offered:** Exactly-once external side effects; uniqueness across unrelated identities; correctness if the effect escapes the transaction.
- **Failure model:** Duplicate, delayed, reordered message; worker crash before/after commit and ack; retry after ambiguous response.
- **Trade-offs:** Durable lookup/write and retention; duplicate becomes a no-op; collisions require payload comparison and explicit policy.
- **Operational cost:** Inbox growth, cleanup, key indexing, conflict alerts, schema evolution, replay controls.
- **Simpler alternatives:** Database unique constraint or conditional update when it naturally enforces the business invariant.
- **Implementation example:** Begin local transaction; insert (consumer, message ID, payload hash) with a uniqueness constraint; if already present, compare hash and skip; otherwise apply domain update; commit; then acknowledge.
- **Known failure modes:** Ack before commit; dedup row expires before replay; same key with changed payload is silently accepted; one external API call occurs before inbox commit.
- **Validation strategy:** Deliver same message concurrently and after simulated crash at every boundary; verify one durable effect and detect key/payload conflict.
- **References:** [RabbitMQ acknowledgements](https://www.rabbitmq.com/docs/confirms); [Kafka delivery semantics](https://kafka.apache.org/documentation/#semantics).

## Replicated state machine with quorum consensus

**Tags:** consensus, leader, critical metadata, durable order

- **Problem resolved:** Establish one agreed command order and replicated state for a small set of safety-critical data.
- **Context:** A single node is an unacceptable failure point, and operations require a coherent order.
- **Preconditions:** Fixed or safely reconfigured membership; durable protocol state; deterministic state machine; majority communication for progress.
- **Guarantees offered:** Under the algorithm's crash assumptions, committed log entries have one order and survive the failures covered by the quorum/durability model.
- **Guarantees not offered:** Progress without quorum; Byzantine tolerance; correct domain logic; atomicity with an uncoordinated external resource.
- **Failure model:** Crash-stop or crash-recovery nodes, delay/loss/duplication/reordering, leader failure, network partition, disk restart as specified.
- **Trade-offs:** Safety and coherent order cost quorum round trips, deployment complexity, and unavailable writes on minority partitions.
- **Operational cost:** Monitor quorum health, commit/applied index, disk latency, election churn, snapshot/compaction, configuration drift, restore.
- **Simpler alternatives:** One durable database with transactions, a single owner with failover, or partition-local ownership.
- **Implementation example:** Persist term, vote, and log; elect one leader with a quorum; append command; replicate and commit by protocol; apply only committed commands deterministically. Return command result only after the documented commit point.
- **Known failure modes:** Volatile protocol metadata; unsafe membership edits; stale leader writes outside the log; nondeterministic transition; false durability claim from memory-only ack.
- **Validation strategy:** Check published safety invariants; inject partitions, restarts, delayed old-leader messages, and reconfiguration faults; verify stable storage and histories.
- **References:** [Raft paper](https://web.stanford.edu/~ouster/cgi-bin/papers/raft-extended.pdf); [Paxos Made Simple](https://lamport.azurewebsites.net/pubs/paxos-simple.pdf).

## Saga with durable orchestration

**Tags:** cross-service workflow, compensation, recovery

- **Problem resolved:** Coordinate a business workflow whose steps commit in separate transactional domains.
- **Context:** No shared transaction protocol is available or acceptable, and a workflow may take long enough that holding locks is impractical.
- **Preconditions:** Each step has an idempotent command/result, durable workflow state, timeout policy, and defined compensation or terminal manual path.
- **Guarantees offered:** Explicit progress and recovery state; completed steps can be retried or compensated according to domain rules.
- **Guarantees not offered:** Atomic rollback; all compensations succeed; one globally consistent snapshot across participants.
- **Failure model:** Duplicate event, timeout with unknown step result, orchestrator restart, participant outage, compensation failure, out-of-order response.
- **Trade-offs:** Eventual resolution and bounded local transactions at the cost of visible intermediate states and more workflow code.
- **Operational cost:** Workflow state storage, stuck-step alerts, retry controls, reconciliation, audit, manual intervention and replay.
- **Simpler alternatives:** One local transaction when data is in one store; 2PC when all participants support it and blocking is acceptable.
- **Implementation example:** Persist a workflow ID and step state before issuing a stable idempotency-keyed reserve command. Record its result, then request payment. On decline, issue a reservation release as a new compensating command.
- **Known failure modes:** Compensation treated as rollback; duplicate step sends; success followed by lost response; missing timeout transition; event choreography hides workflow state.
- **Validation strategy:** Crash between every state write and send; inject duplicate/late results; fail compensation; verify reconciliation reaches completed, compensated, or explicit manual-review state.
- **References:** [Garcia-Molina and Salem, Sagas](https://doi.org/10.1145/38713.38742); [AWS Prescriptive Guidance](https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/saga.html).

## Fenced lease for external resource ownership

**Tags:** lock, lease, stale worker, fencing

- **Problem resolved:** Reject writes from an owner whose lease expired and whose process later resumed.
- **Context:** Multiple workers may operate on a shared resource, and a coordination service grants temporary ownership.
- **Preconditions:** Lock authority issues strictly increasing tokens; every resource write atomically validates the token against the latest accepted value.
- **Guarantees offered:** A storage resource that enforces monotonic tokens rejects an old owner's delayed write after accepting a newer token.
- **Guarantees not offered:** Safety if any write path skips token validation; idempotency of a repeated effect; liveness while authority or resource is unavailable.
- **Failure model:** Paused process, delayed packet, lease expiry, owner replacement, retry after ambiguous storage response.
- **Trade-offs:** Adds token propagation and atomic validation at the resource; correctness is moved to the actual effect boundary.
- **Operational cost:** Token issuance, persisted high-water mark, monitoring rejected stale writes, migration of all protected paths.
- **Simpler alternatives:** Database transaction/unique constraint, compare-and-set version, or partition ownership if those cover the resource.
- **Implementation example:** Acquire lease and obtain generation 42. Include 42 in each write. Storage transaction accepts only if token is greater than or equal to the stored generation according to the chosen idempotent operation contract, and updates the high-water mark atomically.
- **Known failure modes:** Random token mistaken for monotonic fencing; separate non-atomic check then write; two unrelated resources have independent token order; old token accepted after resource restore.
- **Validation strategy:** Pause owner A past expiry; let B acquire and commit; resume A and assert storage rejects A's stale token. Test failover and backup restore of the high-water mark.
- **References:** [Kleppmann on distributed locks](https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html); [etcd API guarantees](https://etcd.io/docs/v3.6/learning/api_guarantees/).

## Partition migration with an explicit cutover

**Tags:** sharding, online migration, rebalance

- **Problem resolved:** Move a range or shard while reads and writes continue without silent loss or split ownership.
- **Context:** A partition is hot, oversized, or needs a different placement.
- **Preconditions:** Stable partition identity; migration epoch; source of truth; catch-up mechanism for concurrent changes; routing control.
- **Guarantees offered:** If the cutover protocol is followed, writes before the epoch are copied and later writes have an authoritative owner.
- **Guarantees not offered:** Zero latency impact; cross-partition atomicity; no data loss if the change stream/checkpoint is incorrect.
- **Failure model:** Copier restart, concurrent writes, stale routing cache, duplicate change record, partial cutover, rollback.
- **Trade-offs:** Bounded foreground impact and online operation at the cost of temporary storage, dual-read/route complexity, and reconciliation.
- **Operational cost:** Copy bandwidth, lag monitoring, conflict inspection, cutover coordination, rollback capacity, cleanup.
- **Simpler alternatives:** Scheduled maintenance window, vertical scale, or retaining the current shard after fixing the workload.
- **Implementation example:** Copy snapshot at log position L; capture changes after L; verify row counts/checksums; fence writes with migration epoch; catch up to watermark W; atomically switch routing; keep rollback read access until reconciliation passes.
- **Known failure modes:** Snapshot/change-log gap; old router writes to source after cutover; dual writes disagree; hot key cannot be split by chosen key.
- **Validation strategy:** Run representative traffic during copy; inject copier and router crashes; compare per-key versions and checksums before and after cutover; test rollback.
- **References:** [Distributed Systems, van Steen and Tanenbaum](https://www.distributed-systems.net/index.php/books/ds4/); [DDIA, 2nd edition](https://www.oreilly.com/library/view/designing-data-intensive/9781098119058/).
