# WebAssembly

WebAssembly runs validated modules with linear memory and a portable instruction model. It can provide isolation, portability, and predictable sandboxing, but end-to-end performance depends on engine, compilation mode, host calls, memory copies, and workload.

Module compilation/instantiation and runtime startup matter for short-lived tasks; AOT/JIT behavior and caching differ across hosts. Linear memory grows in pages and has its own allocation/layout behavior; host language objects are not automatically shared. Copying data across JavaScript/Wasm boundaries, string encoding, and frequent small host calls can dominate computation. Batch calls or keep data in the appropriate side where possible, while respecting ownership and memory limits.

SIMD and threads can accelerate compatible kernels, subject to engine/browser/host support, feature flags, shared memory, and deployment constraints. Benchmark scalar and accelerated paths on target engines. Keep a fallback for unsupported features and account for worker coordination.

Choose Wasm when portability, sandboxing, or reuse of native libraries solves a concrete problem. Compare complete request/runtime cost with the native host implementation, including module load, transfers, memory, and maintenance. Do not assume “near native” means faster than optimized JavaScript, native runtime code, or a remote service for a particular task.
