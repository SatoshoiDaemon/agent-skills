# Capacity planning

Capacity estimates are conditional on a workload, latency/error objective, placement, headroom policy, and failure scenario. State units, data source, horizon, and uncertainty. Distinguish measured sustainable capacity from theoretical model output.

## Practical method

1. Forecast useful operations and workload mix by time window, including seasonality, bursts, growth, retries, background work, and failover redistribution.
2. Measure sustainable throughput for each constrained resource while meeting tail-latency, error, and memory limits. Include autoscaling delay, cold starts, quotas, and downstream service ceilings.
3. Keep explicit headroom for uncertainty, deployments, maintenance, and failure of an instance/zone. Avoid using nominal CPU count or peak bandwidth as usable capacity.
4. Validate the plan with load tests and observe degradation, admission/backpressure, backlog drain, and recovery.
5. Revisit the estimate when code, workload mix, service tier, runtime, data volume, or topology changes.

## Formula reference

- **Little:** `L = λW`. With λ in requests/s and W in seconds, estimate average in-flight requests L. Applies to consistent long-run averages in a stable system; it does not give a tail percentile.
- **Throughput:** `completed useful operations / elapsed seconds`. Keep failed work separate.
- **Idealized worker estimate:** `ceil(arrival rate × mean CPU service seconds / target utilization)`. Assumes parallelizable, evenly distributed CPU work and stable means. It excludes queueing variance, I/O bottlenecks, throttling, retries, and synchronization.
- **Amdahl:** fixed-size speedup from a serial/parallel fraction. **Gustafson:** scaled-size speedup. See [foundations](foundations.md).
- **USL:** model relative throughput across concurrency with contention and coherency terms. Fit to repeated measurements, inspect residuals and parameter uncertainty, and do not extrapolate beyond the observed range as a guarantee.
- **Queue growth:** over a short interval, backlog change is approximately `(arrival rate - service completion rate) × interval`, provided rates and units share a boundary. Real systems have burstiness, drops, priorities, retries, and nonlinear service times.
- **CPU/memory sizing:** measure per-unit work under target mix; include runtime/native memory, request concurrency, cache footprint, and quota limits. Do not divide a host total by a single-operation profile and assume linear scaling.
- **Cost:** multiply attributable billed resource units by the actual price and time window. Include storage, egress, idle/overprovisioned capacity, reservation terms, and billing granularity where relevant.

`perfkit capacity` evaluates Little, Amdahl, Gustafson, USL, throughput, utilization, constant-rate backlog, ideal processing time, workers, and a linear per-worker memory estimate. `perfkit efficiency` calculates resource ratios and an optional CPU-cost projection from a supplied operation forecast. These tools do not fit models to raw samples, forecast demand, or estimate a production bill unless supplied assumptions and billing rates are valid. USL's alpha/beta, worker service time, backlog rates, and memory-per-worker assumptions must be explained in the resulting report.
