# Messaging and asynchronous work

Messaging removes temporal coupling only when callers can tolerate delayed, duplicated, or reordered outcomes. A queue, publish-subscribe channel, and retained event stream have different ownership and replay contracts.

## Delivery, acknowledgement, and effects

- **At-most-once:** a message may be lost, but the broker/consumer path does not redeliver it under its stated model.
- **At-least-once:** an unacknowledged message can be delivered again. The consumer must tolerate duplicate execution.
- **Exactly-once:** always qualify the scope and observable effect. A broker may suppress duplicate producer records or atomically commit consumed offsets with output records within one system. That does not make an external database write, payment API call, email, and offset acknowledgement one atomic effect.

An acknowledgement is evidence only of the event it represents: persisted by the broker, delivered to a consumer, processed by application code, or committed to a downstream store. Visibility timeouts and lost acknowledgements can cause concurrent or sequential duplicate work. Commit an inbox/dedup record and the local effect in the same transaction when that boundary exists. Use the external provider's idempotency key for external effects when available.

Consumer groups normally divide work for one subscription/group; separate groups independently consume the same stream. Ordering is commonly limited to a queue, partition, or key, not global across parallel workers. Retries that reinsert a message can change its relative order. State the ordering scope and poison-message behavior.

## Capacity and recovery

Bound in-flight deliveries, worker concurrency, batch size, memory, and retry rates. **Backpressure** propagates demand or pauses production; **load shedding** rejects work deliberately when capacity is exhausted. A queue without a bound or retention policy turns overload into growing storage use and older work.

Dead-letter queues preserve failures for diagnosis and controlled replay; they do not solve poison messages. Record attempt count, error class, original identity, and trace context. Avoid infinite retry loops. Define retention, replay authorization, schema compatibility, and effect idempotency before replaying old messages.

For job scheduling, define claim/lease semantics, ownership tokens, heartbeat, visibility, checkpoint granularity, cancellation, and recovery. Work stealing helps balance independent tasks but does not make arbitrary side effects safe to repeat. Checkpoints must be durable and correspond to the claimed job version.

Choose scheduling by task shape: FIFO for age/fairness expectations, priority only with starvation controls, and deadline-aware scheduling when jobs have completion budgets. Bound batch size and flush delay: batching can amortize requests and improve throughput, while increasing latency, memory, retry scope, and the number of records affected by one poison item. Specify partial-batch acknowledgement semantics.

Work stealing is most useful when tasks can move between workers and the cost of moving/serializing work is lower than leaving capacity idle. A thief must claim atomically or with a fencing generation; cancellation and recovery must not allow the old owner and thief to both commit side effects. Checkpoint long-running jobs at idempotent boundaries, record the checkpoint with job ownership, and test restart from checkpoints produced by older job versions.

## Sources

See official contracts for [Kafka delivery semantics](https://kafka.apache.org/documentation/#semantics), [RabbitMQ acknowledgements and confirms](https://www.rabbitmq.com/docs/confirms), and [NATS JetStream](https://docs.nats.io/concepts/jetstream). These describe specific product versions/configurations; do not generalize them to all brokers.
