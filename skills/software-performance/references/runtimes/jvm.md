# JVM and managed runtimes

JVM applications have startup, class loading, warmup, JIT compilation, deoptimization, GC, and tiered compilation phases. Separate startup objectives from steady state and run enough representative work to observe the phase that matters.

Use JMH for microbenchmarks and prevent dead-code elimination/constant folding with correct harness practices. A hand-written timer around a short method can measure timer, JIT, and harness artifacts instead of the method. Record JDK, flags, GC, heap sizing, CPU quota, and warmup/fork settings.

JIT inlining, escape analysis, and scalar replacement can remove allocations or dispatch when runtime feedback supports it. Polymorphism, uncommon branches, or profile changes can trigger deoptimization. Inspect JFR/async-profiler and compiler/runtime diagnostics when needed rather than coding to presumed JIT behavior.

GC choice trades throughput, CPU, memory overhead, and pause distribution. Allocation rate, object lifetime, heap headroom, live set, and container limits affect collection. Track allocation and pause quantiles alongside end-to-end tails. Heap used is not RSS; include native memory, thread stacks, code cache, direct buffers, and metaspace.

Virtual threads/coroutines can make blocking task concurrency cheaper in supported JDKs, but they do not increase CPU capacity or remove downstream limits. Validate pinning, connection pools, scheduler behavior, and memory. Use JFR, Java Mission Control, JMH, and exact JDK documentation for version-specific behavior.
