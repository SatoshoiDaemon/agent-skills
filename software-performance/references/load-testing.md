# Load testing and saturation

Use load tests to learn behavior within a declared workload envelope, not to maximize a headline requests-per-second number. Test only authorized, isolated targets; set resource, rate, request, duration, and timeout bounds before starting.

## Test types

- **Load:** exercise expected workload and growth margin.
- **Stress:** exceed expected load in a controlled environment to locate degradation/failure behavior.
- **Spike:** apply an abrupt burst and observe admission, queues, scaling delay, and recovery.
- **Soak:** sustain load to reveal leaks, fragmentation, thermal/power effects, and delayed degradation.
- **Scalability/capacity:** vary a controlled resource or concurrency dimension and find the maximum point that still meets latency, error, and resource constraints.
- **Saturation:** characterize queue growth, tail latency, goodput collapse, and recovery near and beyond the sustainable limit.

Model request mix, data, arrival pattern, client think time, payloads, retries, and background jobs. Ramp up when sudden pressure is not the target. Record effective offered rate, completions, errors/timeouts, dropped generator arrivals, resource use, queue depth, and tail latency. Validate the load generator itself: its CPU, network, connection limits, and coordinated omission can hide service behavior.

## Open-loop and closed-loop

An open-loop generator schedules arrivals independently of response completion and can reveal queueing as latency rises. A closed-loop client sends its next request only after a prior response; when the system slows, offered load falls. Closed-loop is realistic for some interactive clients but can understate overload tail latency (coordinated omission) if used as the only model. Choose based on real arrival behavior and report both when useful.

The bundled `perfkit load` supports fixed-rate open-loop and bounded-concurrency closed-loop HTTP GET requests. Each attempt uses a fresh standard-library opener; it has no controlled connection pool, does not retry, and does not follow redirects. It drops open-loop arrivals when its concurrency cap is full and reports that count; it does not correct latency for skipped arrivals. It defaults to loopback only, caps duration at 120 seconds, rate at 100 requests/second, concurrency at 50, total offered requests at 5,000, and request timeout at 10 seconds. Those limits are protective ceilings, not an endorsement of those values. Remote targets require `--allow-remote` and authorization. Use k6 or another validated tool for realistic protocols, connection reuse, ramp schedules, distributed load generation, checks, and histogram correction.

## Capacity and recovery

Increase load in measured steps and leave time for warmup/steady state. Identify where p95/p99, errors, queue age, or resource ceilings violate objectives; sustainable throughput ends before a flat throughput curve if latency or errors are already unacceptable. After stress/spikes, observe backlog drain, recovery time, and whether resources return to baseline. Estimate simultaneous users from observed think time and request mix, not a direct conversion from RPS without behavior assumptions.
