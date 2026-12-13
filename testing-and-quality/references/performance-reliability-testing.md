# Performance and reliability testing

Choose test type from the question and define a workload from product requirements, observed traffic, deployment topology and SLOs. No latency, throughput, error-rate or resource threshold is universal.

## Test types

- Smoke: validate the script and a minimal operation.
- Load: expected normal or peak workload.
- Stress: behavior beyond expected load and how it degrades.
- Spike: sudden traffic increase and recovery.
- Soak: long duration for leaks, queue buildup and resource drift.
- Capacity/breakpoint: locate a saturation point under controlled load.
- Benchmark: compare an isolated implementation with representative inputs and careful environment control.
- Resilience/chaos: inject a bounded failure to evaluate recovery, only in an authorized, isolated environment.

## Define measurable criteria

Record workload mix, arrival rate or concurrency model, user think time, payload distribution, data volume, cache state, warm-up, duration, environment, client load and version. Measure latency percentiles, throughput, error rate, saturation, CPU, memory, I/O, pool utilization, queue depth, event-loop delay and recovery time when relevant.

Set pass criteria from SLOs or release requirements, with percentile, time window, error budget and sample sufficiency stated. Averages can hide tail latency; coordinated omission can under-report delays when a load generator waits for slow responses before scheduling more work. Validate generator capacity and clock alignment.

## Reliability cases

Inject one controlled fault at a time: dependency timeout, refused connection, partial response, process termination, worker crash, exhausted pool, disk pressure, broker redelivery or stale cache. Assert user-visible degradation, bounded retries, preserved invariants and recovery after the fault is removed.

Chaos engineering is an operational practice, not a substitute for a deterministic regression test. Keep blast radius, abort conditions, observability and recovery plan explicit.

## Safety and interpretation

Never run load or chaos traffic against production without explicit authorization, target limits and a stop condition. Shared CI hardware, noisy neighbors, autoscaling and network variation affect results. Use repeated comparable runs and report uncertainty rather than overclaiming small deltas.
