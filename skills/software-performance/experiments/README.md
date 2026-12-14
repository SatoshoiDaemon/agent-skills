# Experiment lab

Run experiments locally with Python 3.10+ and no package dependencies:

```sh
python experiments/performance_lab.py --help
python experiments/performance_lab.py locality --scale 25000 --repeats 5
python experiments/performance_lab.py cache-stampede --scale 16 --repeats 3
```

Each JSON result records the hypothesis, setup, measured outputs, metrics, limitations, and a reproduction command. `--scale` is capped at 100,000 and repeats at 10. These are teaching demonstrations, not portable performance claims. Repeat on the target system and replace synthetic data with a representative workload before drawing conclusions.

| Experiment | Procedure and observations | Expected direction (not guaranteed) | Main limitation |
| --- | --- | --- | --- |
| Memory locality | `locality`: traverse a matrix row-wise and column-wise; compare elapsed time/checksum. | Row-wise may be faster. | Python object/list traversal dominates hardware-level locality. |
| AoS vs SoA | `aos-soa`: sum one field in tuple records versus a separate list. | SoA can avoid loading unused fields. | Python records are not packed native memory. |
| Asymptotic complexity vs constants | `algorithm-crossover`: list scan and set lookup across sizes. | Scan may win at tiny N; set lookup may scale better. | Integer keys and one operation mix determine crossover. |
| Excessive allocation | `allocation`: build fresh tuples/list versus preallocate outer list; track traced peak. | Preallocation may reduce outer-container cost. | Tuples still allocate; `tracemalloc` adds overhead. |
| Garbage collection | `gc`: create self-cycles, then compare automatic and deferred collection. | Deferred collection shifts work and can increase retained memory. | Synthetic cyclic objects are unlike most production heaps. |
| Event-loop blocking | `event-loop`: compare `time.sleep` on loop thread with `asyncio.sleep`; record ticker lag. | Blocking delays other callbacks. | Short sleep is not CPU serialization and scheduler noise matters. |
| Lock contention | `lock-contention`: shared locked increments versus per-thread local increments. | Local aggregation should avoid lock acquisitions. | CPython GIL prevents conclusions about native parallelism or false sharing. |
| Batching | `batching`: per-item helper calls versus chunked calculation. | Larger chunks may lower dispatch overhead. | Does not include network delay, flush delay, or batch errors. |
| Cache hit ratio | `cache`: repeated deterministic hash computation, with/without in-process memoization. | Memoization may help repetitive keys. | Key cardinality and invalidation are fixed by the toy. |
| Cache stampede | `cache-stampede`: synchronized same-key misses with/without process-local single-flight. | Duplicate origin computations should fall. | Cross-host coordination and failures are not modeled. |
| Bounded concurrency | `bounded-concurrency`: simulate I/O waits with 4 and 16 threads. | More concurrency may overlap waits up to a point. | `sleep` is not a remote dependency or CPU work. |
| Queue growth and saturation | `queue-saturation`: compare arrivals below and above service rate with a fixed queue cap. | Above-capacity backlog grows and eventually rejects. | Deterministic rates omit variance, priority, and retries. |
| Tail latency | `tail-latency`: sample a seeded 99% fast / 1% slow mixture. | High percentiles expose a slow minority. | Mixture probabilities are deliberately synthetic. |
| Coordinated omission | `coordinated-omission`: compare fixed open arrivals and a response-driven closed client around a simulated stall. | Closed-loop client issues fewer samples during the stall. | Illustrative simulation, not histogram correction. |
| Inconclusive regression | `statistical-inconclusive`: compare seeded samples with a small shift, bootstrap interval, and practical threshold. | Verdict should remain inconclusive for this fixed seed and setup. | Synthetic independent samples illustrate classification, not a universal test. |
| Serialization and compression | `serialization`: time JSON encoding and zlib of the same payload; compare output bytes. | Compression reduces bytes but adds CPU. | No network transfer or alternative codec is measured. |
| Abstraction overhead | `abstraction`: direct function versus one wrapper. | A hot extra call may add overhead in this interpreter. | Compiler/JIT inlining differs across runtimes. |
| Connection pooling | `connection-pooling`: local HTTP/1.1 requests with new versus reused TCP connection. | Reuse can avoid connection setup. | No TLS, DNS, WAN, proxies, or remote server load. |
| False sharing | Use `false_sharing.cpp` with two threads incrementing adjacent versus cache-line-separated native atomics. | Padding may improve scaling if the chosen layout shares a coherence line. | Cache-line size, placement, compiler, atomic implementation, and architecture vary; Python cannot isolate this mechanism. |

## Native false-sharing procedure

Build with an optimizing compiler and run several times on an otherwise idle machine:

```sh
c++ -O3 -std=c++17 experiments/false_sharing.cpp -pthread -o /tmp/false_sharing
/tmp/false_sharing 10000000
```

The program prints timing only; verify equal final counts. Repeat with different iteration counts and inspect CPU placement/counters if available. The 64-byte alignment is an explicit experimental assumption, not a portable cache-line guarantee. Keep threads on separate cores only if affinity is part of the question, and report how they were placed.

## Topics requiring a real workload

Use the same hypothesis/result template for production-relevant connection pool size, cache stampede failure modes, open-loop versus closed-loop load, storage random/sequential I/O, compression algorithm choice, browser interactions, V8/JVM warmup, and container CPU/memory limits. Use disposable local services or authorized test environments. Do not use artificial lab ratios as expected production gains.
