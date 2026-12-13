# Performance foundations

Use a metric that reflects the user or system objective, and define its measurement boundary before comparing numbers.

## Metrics and boundaries

- **Latency / response time** is elapsed time across a defined request boundary. It may include queueing, network, service, retries, serialization, and client work. **Service time** is time receiving service; **queueing time** is time waiting. Instrument boundaries explicitly instead of inferring these components from one end-to-end number.
- **Throughput** is completed work per time. **Goodput** counts useful successful work, excluding errors, retries, duplicates, or discarded work. Offered rate and completion rate diverge under overload.
- **Utilization** is the fraction of a resource's available capacity in use. **Saturation** indicates queued or delayed work caused by lack of capacity; it can rise sharply before utilization appears fully pinned. **Capacity** is workload-specific sustainable goodput under stated latency, error, and resource constraints.
- A **percentile** describes a rank in a measured distribution. p99 is not the maximum and is not a promise that each request takes less than that value. Report sample count, time window, histogram precision, aggregation method, and population. Averages and percentiles over aggregates can hide mixed populations.
- **Tail latency** matters when requests fan out, users wait on serial paths, or shared queues delay many callers. See [The Tail at Scale](https://doi.org/10.1145/2408776.2408794).

Do not compare metrics with different boundaries, populations, units, success definitions, cache states, or time windows. For example, CPU time per successful request can improve while user latency worsens because queueing increased.

## Bottlenecks, queues, and critical paths

A bottleneck is the constrained resource or dependency that currently limits the objective. It can move after an optimization. Use end-to-end traces to identify serial dependencies; component durations may overlap, so their sum may exceed wall time. The critical path is the longest dependency chain that determines completion time. Reducing work outside that path may lower resource consumption without improving response time.

Queueing explains why response time can rise nonlinearly near a service's sustainable limit. In the special M/M/1 model with Poisson arrivals, exponential service times, a single server, and a stable arrival rate λ below service rate μ, mean time in system is `1 / (μ - λ)`. Real services frequently violate those assumptions; use this equation to understand shape, not to forecast a production percentile.

**Little's Law** relates long-run averages for a stable system with consistent boundaries: `L = λW`, where L is average work in the system, λ is average effective arrival/completion rate, and W is average time in the system. Units must agree: requests = requests/second × seconds. It does not predict a distribution or guarantee stability. During unbounded queue growth, a steady-state estimate may not apply.

For resources, use **USE**: utilization, saturation, errors for each relevant resource. For services, use **RED**: request rate, errors, duration. Neither is a diagnosis by itself; relate measurements to workload and traces.

## Parallel speedup and scaling

- **Amdahl's Law**, `S(P) = 1 / ((1 - f) + f/P)`, models fixed-size speedup when fraction f can be parallelized over P workers. It ignores communication, synchronization, imbalance, scheduling, and resource contention, so actual speedup is often lower.
- **Gustafson's Law**, `S(P) = P - s(P - 1)`, describes scaled problems when serial fraction s remains approximately constant while parallel work grows. It answers a different question than fixed-size speedup.
- **Parallel efficiency** is `S(P)/P`. A throughput increase can still be inefficient if it consumes proportionally more CPU or memory.
- **Universal Scalability Law (USL)** is often written as `C(N) = N / (1 + α(N-1) + βN(N-1))`, with contention α and coherency β estimated from concurrency/throughput observations. Fit only over representative measurements; extrapolation is fragile and coefficients are not hardware-independent truths.

## Workload classes and trade-offs

CPU-bound work is limited by computation, execution throughput, or synchronization on a CPU path. I/O-bound work waits for disk, network, locks, or other services. Memory-bound work may be limited by bandwidth, latency, allocation/GC, or capacity. Most applications mix these classes and the mix changes under load.

Latency, throughput, memory footprint, cost, and reliability can trade off. Batching can improve goodput while increasing per-item delay. Compression can reduce transfer bytes while spending CPU. More caching can reduce backend work while increasing serialization, stale reads, or remote cache traffic. Report which objective improved and which constraints moved.

## Reading list

See [SOURCES.md](../SOURCES.md) for Little (1961), Amdahl (1967), Gustafson (1988), Gunther's USL, and primary platform references.
