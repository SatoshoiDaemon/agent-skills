# Python runtime performance

Python's interpreter and object model add overhead to many per-item operations, but native libraries, I/O waits, algorithm choice, and data size often dominate. Profile first; do not assume a rewrite is necessary.

## Execution options

Use built-in containers and operations that match the data/workload. Vectorization in NumPy or another native library can amortize Python dispatch over arrays, but conversion, copies, temporary arrays, and memory bandwidth may erase gains. Native extensions move compute across a boundary with build/ABI and data ownership costs.

The GIL in conventional CPython builds limits simultaneous Python bytecode execution across threads. Threads still help overlap blocking I/O and native code that releases the GIL. Multiprocessing uses separate interpreters and can parallelize CPU work, but startup, serialization, IPC, duplicated memory, and pool sizing matter. Free-threaded CPython builds/versions have different compatibility and performance characteristics; verify the exact build and extension ecosystem rather than extrapolating.

`asyncio` multiplexes I/O only when code yields. Blocking functions inside the event loop stall unrelated tasks; use a bounded executor or async API where appropriate. `cProfile` provides deterministic call counts/timing with overhead; `py-spy` samples externally; `tracemalloc` traces Python allocations but not every native allocation. Benchmark and profile production-like builds/data.

Reduce repeated work and object churn before relying on interpreter-specific micro-optimizations. Measure memory and wall/CPU time, not just line timing. Tools that instrument every allocation or line can heavily distort runtime and may be inappropriate for latency claims.
