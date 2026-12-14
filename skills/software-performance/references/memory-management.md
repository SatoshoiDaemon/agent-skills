# Memory management

Analyze allocation rate, live retained objects, resident memory, and memory pressure separately. Heap size, RSS, and allocation traffic are different quantities.

## Memory layers

The stack commonly stores call frames and small-lived local values; the heap stores dynamically managed objects. Runtime representation, allocator arenas, fragmentation, and native allocations can make process RSS differ from language-level live heap. Virtual address space is not resident memory. RSS includes resident private and shared pages and can remain high after objects are freed because an allocator may retain arenas.

The working set is the memory actively reused by the workload. Page faults map or fetch pages; major faults can require storage I/O. Copy-on-write shares pages until mutation. Memory mapping can reduce copies or expose files lazily, but page faults, lifetime, and writeback still cost resources. Zero-copy is boundary-specific: buffers may avoid one copy but still require validation, ownership, or NIC/kernel transfer work.

Internal fragmentation wastes space inside allocated blocks; external fragmentation leaves free space split into unusable regions. Pools/arenas amortize allocation and can improve locality when lifetimes align; they also retain memory and complicate reuse. Object pooling can reduce allocator/GC pressure but may increase retained heap, reset bugs, contention, and cache pollution. Use only after profiling allocation cost.

## Managed runtimes and diagnosis

Garbage collectors trade mutator work, memory headroom, throughput, and pause behavior. Generational collectors exploit the observed short lifetime of many objects, but promotion and old-generation collections can create tail spikes. Allocation pressure may matter even when retained heap is stable. Reference counting provides prompt reclamation but can add per-reference work and cycles without cycle handling. Ownership/lifetime systems can eliminate many runtime checks/reclamation costs at the language level but do not guarantee a good memory layout.

Use allocation profiles to find churn and heap snapshots/dominator trees to find retained paths. A growing class count or snapshot delta is a candidate, not proof of a leak; workload cardinality and snapshot timing can explain growth. Compare after the same workload phases and expected cleanup/GC. Monitor RSS, heap used/committed, allocation rate, GC pauses, and container memory pressure together.

Containers may be OOM-killed at a cgroup limit even when host-level free memory looks healthy. Track `memory.current`, `memory.max`, working set, and OOM events when available. Leave headroom for native/runtime overhead, bursts, page cache, and sidecars; avoid estimates based only on a quiet average.

The bundled `perfkit memory` tool analyzes RSS time series or normalized object census JSON. CSV requires `time_seconds,rss_bytes`; optional `allocated_bytes` should be a cumulative counter and `gc_phase` can label `post_gc`/`after_gc` samples. It reports growth candidates only; it does not parse V8, JVM, Python, or native snapshot files. Use the runtime's supported heap tools and retaining paths for those formats.
