# Node.js, JavaScript, TypeScript, and V8

TypeScript performance is the performance of the emitted JavaScript plus runtime behavior. Record Node/V8 versions, build target/transforms, native dependencies, and hardware.

## Event loop and parallel work

Node's event loop executes JavaScript callbacks and drains microtasks according to runtime scheduling rules. A long synchronous callback—large JSON parse/stringify, crypto, compression, or CPU loops—blocks that thread and delays every queued request. Track `monitorEventLoopDelay`, event-loop utilization, request latency, and CPU profiles together. Libuv's worker pool handles selected native operations; it does not automatically parallelize arbitrary JavaScript CPU work. Worker threads can parallelize CPU-bound JavaScript but add startup, messaging, transfer/copy, memory, and scheduling costs. Bound workers and queues.

`process.nextTick()` and Promise microtasks have scheduling priority relative to event-loop phases; recursively producing microtasks can delay I/O callbacks. Use the exact Node version's event-loop guidance when diagnosing ordering or starvation. Promises and closures are not inherently a performance problem; measure allocation/call frequency before reducing them.

Async I/O improves overlap for waiting operations; it does not make CPU computation faster. Streams and backpressure prevent a fast producer from exhausting memory when the consumer is slower. Avoid unbounded `Promise.all` over large or externally controlled work; use bounded concurrency and cancellation.

## V8 behavior

V8 uses feedback, inline caches, hidden classes/maps, JIT tiers, and deoptimization. Stable object shapes and types can enable optimization; polymorphism or unexpected values can reduce it, but do not rewrite readable code around a presumed hidden-class issue without a profile/deoptimization trace. JIT warmup and tiering make short benchmarks especially misleading. Garbage collection responds to allocation, reachability, heap limits, and runtime version; monitor pauses and allocation rate, not heap size alone.

Use `node:inspector` CPU profiles/heap snapshots, `node:perf_hooks`, async hooks only when needed, and supported runtime flags. Profiling can perturb JIT and GC. For heap snapshots, compare retaining paths and equivalent phases. Buffers/typed arrays can avoid some object overhead but may allocate outside the ordinary JS heap; track external memory/RSS as well.

TypeScript types are erased in typical compilation and do not inherently make runtime execution slower. Transforms/polyfills, bundle output, module loading, source maps in development, and type-generated code can change behavior; inspect built artifacts and measure the production build.
