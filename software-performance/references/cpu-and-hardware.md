# CPU and hardware

Modern CPUs overlap work and hide some latency, but they do not make all instruction sequences or memory layouts equivalent. Use counters and profiles to learn which limit is active.

## Core and cache behavior

Registers are fastest and smallest; L1/L2/L3 caches serve cache lines; DRAM has much higher access latency and finite bandwidth. A cache hit rate is meaningful only with the access volume and working set. Temporal locality reuses data soon; spatial locality uses nearby addresses. Pointer-heavy structures can incur cache and translation misses despite low instruction counts. Page size and translation lookaside buffer (TLB) misses can matter for large scattered working sets.

Branch prediction guesses control flow. Mispredictions discard speculative work and refill the pipeline. Branchless rewrites can help some data-dependent loops but can increase instructions or do unnecessary work. Measure with representative distributions. Instruction-level parallelism and out-of-order execution overlap independent operations; dependencies and memory stalls limit this. SIMD processes several values per instruction where data type, alignment, compiler, and algorithm permit.

Use hardware counters such as cycles, instructions, IPC, cache misses, and branch misses as context, not a universal score. Counters can be multiplexed, unavailable in virtualized or restricted environments, or attributed imprecisely. Normalize by useful work and compare a fixed build/workload.

## Parallel hardware and OS interaction

Cache coherence keeps shared data consistent across cores. False sharing occurs when independent frequently written variables share a cache line, causing coherence traffic. NUMA systems have locality-dependent memory latency and bandwidth; placement and first-touch policy can matter. CPU affinity can reduce migration noise or improve locality but may also pin work badly and reduce scheduling flexibility.

Context switches and synchronization spend time without useful application work. Frequency scaling, turbo, thermal throttling, power limits, noisy neighbors, and virtual-machine scheduling affect clock and repeatability. Record the effective CPU quota and affinity, not just nominal core count.

x86-64 and ARM64 differ in instruction sets, memory models, vector extensions, cache topology, and platform implementations. Do not generalize a microbenchmark or a hardware-specific intrinsic across them. Prefer portable compiler/runtime optimizations until a measured target justifies specialization; keep a correct fallback and test dispatch.

## Diagnostic method

1. Confirm sustained CPU demand and identify whether all cores or one thread is busy.
2. Sample hot and off-CPU paths; correlate counters with the same workload window.
3. Check for throttling, frequency changes, context switches, affinity, quota, and contention.
4. Test locality, branch, vectorization, or instruction hypotheses in isolation.
5. Recheck end-to-end latency, goodput, power/thermal behavior, and another supported architecture where relevant.

Sampling and counters add overhead. Read [profiling](profiling.md) and consult the OS/hardware's native documentation for event definitions and permissions.
