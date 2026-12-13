# Communication and service boundaries

Choose a protocol for its contract and failure semantics:

- **RPC/gRPC** gives typed request-response and streaming interfaces but preserves network ambiguity, deadlines, cancellation, and version compatibility concerns.
- **REST/HTTP** uses resource-oriented semantics and broadly supported tooling. A response timeout does not prove that a write did not commit; method idempotency and stable request keys matter.
- **WebSockets** maintain a bidirectional connection but need reconnect, replay, flow control, authentication refresh, and sequence/reconciliation rules.
- **Asynchronous messaging** separates caller and worker time but introduces delivery, retention, ordering, replay, and eventual-result contracts.

Synchronous calls create a dependency chain. For a request path with multiple serial remote calls, tail latency and availability compound; each hop can hold resources while waiting. Use deadlines, bounded concurrency, circuit breaking where appropriate, and remove synchronous dependencies that are not needed for the response.

## Contracts and deployment evolution

Version requests and events for additive evolution: tolerate unknown optional fields, preserve defaults, avoid changing the meaning of an existing field, and support old consumers during rolling deployment. Use expand–migrate–contract changes: deploy readers that understand both shapes, write the new shape, migrate data, then remove old support only after all consumers are compatible.

Service discovery and load balancing select reachable endpoints; they do not guarantee the endpoint is current, healthy for a specific operation, or safe to retry. Connection pools, DNS TTL, endpoint draining, and sticky sessions affect rollout behavior.

Propagate a trace/correlation context and deadline, but treat headers as untrusted input at public boundaries. Keep cancellation semantics explicit. Streaming requires bounded buffers, flow control, half-close behavior, and a policy for disconnect/reconnect. Backpressure must cross each layer rather than allowing unbounded buffering.

Test N/N+1 rolling deployments, delayed messages, duplicated requests, incompatible enum values, unknown fields, and an old client reconnecting after a schema change. Inspect actual generated wire contracts and provider behavior.
