# Rust and native code

Native languages expose compiler, layout, allocator, and hardware choices; they do not guarantee an application-level speedup. Use optimized build settings and benchmark the actual binary and target.

## Rust mechanisms

Ownership and borrowing encode lifetimes without tracing GC, but cloning, allocation, reference counting, and data layout still cost resources. Monomorphization specializes generic code and can improve dispatch/inlining at the cost of binary size and compile time. Static dispatch enables optimization; dynamic dispatch adds indirect calls and may improve code size or extensibility. Iterators and other abstractions can compile away, but verify generated behavior when a measured hotspot justifies it.

Bounds checks protect indexing and are often eliminated when the compiler can prove safety. Do not use `unsafe` to remove checks without evidence and a correctness proof. SIMD/intrinsics and explicit alignment are target-sensitive; provide correct fallback paths and test on every supported architecture.

## Benchmark and compiler controls

Use release/optimized builds, record `rustc`, target triple, flags, allocator, and LTO/PGO settings. Benchmark harnesses can change inlining and dead-code elimination; use Criterion or an equivalent method, black-box outputs appropriately, and validate with profiles/counters. Link-time optimization and profile-guided optimization can help whole-program or representative workloads but increase build cost and can overfit profile inputs.

Async runtimes such as Tokio multiplex tasks; async primarily overlaps waiting. Avoid blocking runtime workers with synchronous CPU or I/O. Bound task spawning, channels, and blocking pools; scheduler, work-stealing, and wake-up costs depend on task size. Separate CPU-heavy work if needed.

Rewriting code in Rust/C/C++ is justified when an evidenced CPU or memory bottleneck dominates and the expected gain outweighs migration, safety, integration, and maintenance costs. Compare equivalent behavior and include end-to-end costs.
