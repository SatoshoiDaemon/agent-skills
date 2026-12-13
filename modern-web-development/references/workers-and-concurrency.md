# Workers and concurrent browser work

Move work off the main thread only when profiling shows CPU contention that affects interaction or rendering. Workers improve responsiveness by isolating computation, but add startup, serialization, coordination, memory, and battery cost.

## Choose the execution context

- Main thread: DOM work, small calculations, quick responses to user input.
- Dedicated Worker: CPU-heavy independent work owned by a page/component; no DOM access.
- Shared Worker: coordination among same-origin documents when lifecycle and browser support fit the use case.
- Service Worker: network interception, offline/cache behavior, and event-driven background proxy for controlled pages; not a persistent general-purpose worker.
- WebAssembly: useful for portable compute kernels or existing compiled code, but still consumes CPU; it does not itself parallelize work.
- GPU: parallel data workloads or graphics where data transfer/setup and device support justify it.
- Remote compute: large models, data, or tasks beyond device memory/battery, with network, privacy, cost, and latency trade-offs.

## Communication and memory

Batch messages instead of sending many small objects. Use transferable ArrayBuffers/ImageBitmap/MessagePort when ownership can move and copying is expensive. Transfer detaches the sender's buffer; ensure no later code depends on it. Structured cloning copies supported graphs but can allocate substantially. Consider shared memory only when synchronization complexity is justified.

SharedArrayBuffer and Atomics require cross-origin isolation in browsers. Configure COOP and COEP consistently and verify CORP/CORS for all subresources; this affects embedding and third-party resources. If isolation cannot be guaranteed, use message passing as a fallback. Shared memory adds data races and can make UI bugs nondeterministic.

## Scheduling and cancellation

Give each job an ID or AbortSignal and ignore/cancel obsolete work. Workers do not generally abort a synchronous compute loop automatically; implement cooperative cancellation points or terminate/recreate a dedicated worker when safe. Add worker and message listeners with explicit lifetime. Handle worker errors, startup failure, message validation, and shutdown.

Measure task duration, queue delay, serialization, transfer, worker startup, peak memory, and UI frame responsiveness. Workers can worsen performance for small tasks or devices with limited cores. Respect visibility and user preferences; pause optional background work to reduce battery drain. Provide a main-thread or server fallback when the capability is optional.

