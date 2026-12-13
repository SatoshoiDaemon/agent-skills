# WebAssembly, Canvas, WebGL, and WebGPU

Choose computation from a representative workload and a concrete target device. WebAssembly, workers, and GPU APIs are implementation choices, not automatic speedups.

## Decision sequence

1. Profile the existing JavaScript and identify a CPU-bound algorithm, large batch, or graphics bottleneck.
2. Reduce algorithmic and data-transfer cost first. Keep ordinary UI and small computations in JavaScript on the main thread.
3. Move independent CPU work to a Worker when its messages and memory footprint are manageable.
4. Consider WebAssembly for existing native code, predictable numerical/codec workloads, or measured hot kernels. Account for compile/instantiate time, module size, JS/Wasm boundary calls, memory growth, debugging, toolchain, and security review.
5. Use Canvas 2D for immediate-mode 2D drawing; transfer control to OffscreenCanvas in a worker only when ownership, rendering pipeline, and fallback are designed.
6. Use WebGL/WebGPU when scene complexity or data-parallel math warrants a graphics API. WebGPU is newer and capability/hardware dependent; detect adapters/features and handle requestDevice failure or unavailable GPU.
7. Use remote processing when local latency, memory, battery, or model constraints dominate and privacy/transfer/cost permits.

## Correctness and fallback

Preserve rendering access for Canvas content through meaningful text, DOM overlays, accessible controls, or an equivalent representation. Canvas is not a semantic UI. Provide keyboard and screen-reader access to actions and data.

Handle context loss, worker startup/error, GPU adapter/device failure, resource exhaustion, and device loss. Do not assume GPU API presence means a suitable adapter or performance win. Limit allocations, reuse buffers/textures, and release resources. Avoid compiling a large Wasm module synchronously during an interaction.

SharedArrayBuffer, Atomics, and threaded Wasm require secure and cross-origin-isolated deployment in browsers. Check COOP/COEP, subresource CORP/CORS, hosting/CDN behavior, and fallback before implementation. Atomics need explicit ownership and wait/notify design. Do not block the main thread with blocking waits.

Benchmark end-to-end on target hardware: transfer and startup, first useful result, steady-state throughput, peak memory, battery/thermal behavior, and fallback path. Compare equivalent algorithms and outputs. A microbenchmark of the kernel alone is not enough.

