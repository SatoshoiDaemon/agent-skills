# Resource efficiency and economics

Optimize useful work per cost/resource, not an isolated utilization number. High utilization can indicate efficient use or insufficient headroom; low utilization can hide serial bottlenecks, throttling, waiting, or a poorly chosen denominator.

## Comparable metrics

- CPU-seconds per successful operation and operations per CPU-second (single-core-equivalent efficiency).
- Peak/steady memory for a workload, measured memory per operation when available, plus allocation rate and GC cost.
- Throughput per unit of memory, IOPS, network bytes, or energy when that resource matters.
- Cost per successful request/job/active user, cost per GB transferred, or cost per useful batch.
- Error/retry and tail-latency cost alongside resource savings.

Compare identical useful work, quality, output size, retention/freshness, region, and billing boundary. CPU utilization can fall because work moved to a more expensive remote dependency; total cloud cost can rise. Resource averages can hide noisy tenants and per-operation spikes.

## Decision economics

Estimate gross savings from measured unit reduction × forecast workload × actual billing rate, then account for engineering time, implementation/operational risk, maintenance burden, capacity reservations, and displaced priorities. Validate under realistic scale and for enough time to cover autoscaling/cache/GC behavior. A one-percent CPU reduction may be irrelevant if it does not change a billed tier or capacity step; a small memory change may matter if it prevents OOM or enables consolidation.

Performance budgets should reflect user and business objectives, variation, and deployment environment. Set warning/failure thresholds with owners and measurement windows. Make CI gates tolerant of known noise but sensitive enough to catch material regressions; track uncertainty and re-baseline only with explicit evidence.

`perfkit efficiency` accepts operation count, wall/CPU seconds, peak bytes, optional network bytes, and optional CPU-hour/egress-per-GiB prices. It computes resource ratios and known variable cost per operation with a forecast projection. The cost projection omits provider billing details, shared capacity allocation, storage, energy, and idle costs; it is not a bill. Use operations as requests, jobs, or active-user periods only when the measured work unit is defined consistently.
