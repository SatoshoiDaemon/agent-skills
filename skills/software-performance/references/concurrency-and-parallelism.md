# Concurrency and parallelism

Concurrency structures overlapping progress; parallelism executes work simultaneously. Neither automatically increases throughput. Choose a bound from resource capacity and downstream limits.

## Execution models

Threads share an address space and can run CPU work in parallel up to available cores/runtime limits; processes isolate memory but add IPC and startup cost. Coroutines/fibers make large numbers of waiting tasks cheaper only if blocking operations yield correctly. Event loops multiplex asynchronous I/O but a long synchronous callback blocks all work on that loop. Worker pools isolate parallel work but need queue limits and cancellation behavior.

Task granularity must amortize scheduling and communication. Tiny tasks can cost more to schedule than compute; coarse tasks reduce coordination but increase imbalance and tail latency. Work stealing helps balance irregular tasks but adds queues and synchronization. Oversubscription creates runnable workers beyond useful CPU capacity, causing context switches, cache eviction, and queueing.

## Coordination and contention

Mutexes, semaphores, and read-write locks serialize or coordinate access. Measure wait time and contention, not just lock counts. Atomics avoid some blocking but still incur cache-coherence cost and memory-order constraints. Lock-free algorithms avoid blocking under specific progress guarantees; they are harder to prove and may use more CPU, retry work, and memory. Wait-free guarantees progress per operation under its formal assumptions and is not a synonym for “fast.”

False sharing occurs when independent writes invalidate a shared cache line. Thread starvation means work does not receive scheduled resources; priority inversion occurs when a high-priority task waits on a lower-priority holder. Both require scheduler/runtime-aware evidence. Keep critical sections short, preserve invariants, and use backpressure rather than allowing unbounded queued work.

## Bound concurrency and load

Set explicit caps for worker count, in-flight requests, queue length, retries, and per-downstream connections. Tie them to CPU service demand, memory per task, downstream service limits, and acceptable queue latency. Use separate pools or quotas for CPU-bound and I/O-bound work when isolation matters. On cancellation or overload, shed or reject work intentionally and expose the result; silently accumulating backlog converts overload into long latency and eventual resource exhaustion.

Estimate ideal worker count from arrival rate × service time, then include variance, non-CPU work, retries, quotas, and headroom. Measure throughput and tail latency across concurrency steps. If additional workers lower goodput, inspect contention, queue depth, throttling, lock waits, memory bandwidth, and remote limits before raising the limit again.

The [load-testing reference](load-testing.md) describes arrival models; the [CPU reference](cpu-and-hardware.md) covers locality and hardware contention.
