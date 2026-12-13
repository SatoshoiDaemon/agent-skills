# Networking, fetch, streams, and realtime communication

Treat the network as delayed, partial, untrusted, and interruptible. Provide explicit loading, error, retry, cancellation, and stale-data behavior.

## Fetch and HTTP

Use Fetch with explicit method, headers, credentials, mode, cache behavior, and AbortSignal appropriate to the request. Fetch resolves for HTTP error status; check response.ok/status and validate content type and payload shape before using data. Do not expose secrets in URLs or log credentials. Respect server cache directives and distinguish the HTTP cache from application/service-worker caches.

Use streaming Response bodies for large or progressive data. Consume reader chunks with backpressure; cancel and release the reader on abort, parse failure, navigation, or component teardown. Apply size/time limits to untrusted or unbounded streams.

## WebSocket and Server-Sent Events

Use WebSocket for bidirectional low-latency messages and SSE/EventSource for server-to-client event streams when the server and product contract fit. Both need explicit connect, open, message, error, close, reconnect, and authentication behavior. Do not retry permanent authorization/protocol failures forever.

Use exponential backoff with jitter and a maximum delay/attempt policy. Reset backoff after a stable connection, avoid synchronized reconnect storms, and stop reconnecting when the page/session is no longer interested. Revalidate credentials and subscriptions after reconnect. Deduplicate using event IDs/sequence numbers when repeated delivery is possible.

## Backpressure and offline

Limit client send queues and pause/slow producers when the receiver cannot keep up. WebSocket has no built-in application-level backpressure contract; monitor bufferedAmount and apply bounded queues/drop/coalesce policies appropriate to the data. For SSE, EventSource manages reconnection but application code still needs event ordering, Last-Event-ID semantics, and stale data handling.

On offline or flaky connections, distinguish queued, sent, acknowledged, and failed mutations. Do not report success merely because the client stored an operation. Provide a cancellation or retry path and idempotency keys for retryable mutations when supported. See storage.md and progressive-web-apps.md for durable offline queues and synchronization.

