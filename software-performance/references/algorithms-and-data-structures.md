# Algorithms and data structures

Choose an algorithm and representation for the actual operation mix, data size, skew, access order, mutation pattern, and memory limits. Big-O narrows possibilities; it does not predict a crossover point on a real machine.

## Complexity and crossovers

State time and space bounds, input assumptions, and worst/average/amortized case. Amortized O(1) insertion can still cause occasional resize pauses. A linear scan can beat a hash lookup for small contiguous collections because it avoids hashing, allocation, and pointer chasing. Estimate the crossover with representative data and measure both latency and memory.

Account for constants and cache behavior. O(N log N) sorting does not dominate every small input over a simpler O(N²) algorithm. Early exits, data already ordered, comparator cost, branch predictability, key distribution, and allocation can change results. Measure warm and cold working sets separately when relevant.

## Structure selection

- **Arrays/vectors:** compact contiguous traversal and indexed access; insertions in the middle shift elements and growth can allocate/copy.
- **Linked lists:** local insertion/removal can be cheap only after locating a node; pointer chasing, per-node allocation, and poor locality often dominate traversal.
- **Hash tables:** expected constant-time lookup under suitable hashing/load factors; memory overhead, resize, collision behavior, and random access patterns matter.
- **Trees/heaps:** maintain ordering or min/max with logarithmic operations; node layout and comparator cost may outweigh asymptotic benefits at small N.
- **Tries:** useful for prefix/search structure; size depends on alphabet and path sharing and can be memory-heavy.
- **Bitsets/packed columns:** reduce memory and process many flags compactly, especially with word/SIMD operations; encode/decode and mutation costs matter.
- **Probabilistic structures:** Bloom filters trade false positives for compact membership screening; they must not be used as proof of absence without checking the backing store.

## Design techniques

Memoization and dynamic programming trade memory for repeated-work reduction; cache key cardinality and invalidation bound their value. Incremental algorithms reuse prior work when updates are small, but must handle invalidation correctly. Batch independent operations to amortize fixed overhead while bounding added latency and memory. Optimize the critical path first; reducing total instructions away from the path may save capacity but not response time.

Cache-aware algorithms choose blocks to fit a measured cache hierarchy; cache-oblivious algorithms use recursive structures intended to work across block sizes. Both depend on actual access patterns, compiler layout, and hardware. Structure of Arrays (SoA) can improve streaming/vectorized access to selected fields; Array of Structures (AoS) can improve access to all fields of each record. The right form follows the fields read together.

Do not choose a structure from a static complexity table alone. Benchmark realistic sizes, key skew, read/write ratio, mutation rate, working-set size, and allocator/runtime version. Include memory footprint and tail behavior.
