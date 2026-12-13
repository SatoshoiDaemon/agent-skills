# Network and communication performance

Network time includes name resolution, connection establishment, TLS, queueing, congestion, transmission, server processing, and response transfer. A remote request's wall time is not equal to server CPU time.

## Latency, capacity, and protocol

Bandwidth is transfer capacity; bandwidth-delay product estimates in-flight data needed to fill a path: `bandwidth × RTT` (use consistent bit/byte units). TCP provides ordered reliable byte streams with congestion control; UDP exposes datagrams without TCP's delivery guarantees. TLS handshakes add round trips and cryptographic work, while session resumption and connection reuse can amortize setup cost. Pool sizing has trade-offs: too few connections queue callers; too many increase server state, contention, or network pressure.

HTTP/1.1 can reuse connections but may serialize requests per connection depending on client behavior. HTTP/2 multiplexes streams over one TCP connection but packet loss can delay streams at the transport layer. HTTP/3 uses QUIC over UDP and can reduce some head-of-line effects, with different CPU and deployment costs. These protocol capabilities do not guarantee application-level parallelism.

## Payload and round trips

Large payloads increase transfer time and memory; compression can reduce bytes at the cost of CPU and latency. Serialization/deserialization can dominate small local or network calls. Compare CPU, bytes, latency, and compatibility for JSON, Protocol Buffers, MessagePack, or other encodings using real schemas and payloads. Streaming can bound memory and deliver early output but changes error handling and framing.

Batching, request coalescing, and reducing N+1/chatty calls amortize round trips. They can increase per-item delay, payload size, and retry blast radius. Bound batch size and flush delay. Prefer a few meaningful operations over many tiny remote calls, but preserve failure isolation and deadlines.

Track connections, DNS/TLS time, RTT, retransmissions, throughput, payload sizes, client pool wait, downstream spans, and errors. Interpret local-loopback tests separately from WAN tests; loopback removes real network and middlebox behavior. See [load testing](load-testing.md) for arrival-rate caveats.

**WebSockets** maintain a bidirectional connection and can avoid polling/handshake repetition for interactive streams, but each open connection consumes state and requires heartbeat, reconnect, fanout, and backpressure policy. The browser WebSocket API does not expose automatic receive backpressure; a faster producer can grow buffers or block the main thread. Bound message queues and compare against streaming alternatives when sustained flow control matters.
