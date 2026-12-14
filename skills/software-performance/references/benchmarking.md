# Benchmark design

Pick the benchmark level that preserves the behavior relevant to the decision: microbenchmark for a small isolated mechanism, component benchmark for an API or subsystem, system benchmark for end-to-end workload and resource interactions. A microbenchmark cannot establish a service-level improvement by itself.

## Workload and controls

Define useful work, request mix, dataset shape/size/skew, arrival model, concurrency, response sizes, error policy, cache state, and measurement boundary. Prefer anonymized representative data or a controlled generator with fixed seeds. Synthetic workloads are useful when their assumptions are explicit; vary the dimensions that affect behavior.

Record code/build/runtime versions, compiler flags, hardware, CPU quota/affinity, OS, tool versions, and relevant configuration. Separate startup from steady state when appropriate. For JIT-managed runtimes, warm up enough to observe steady and tier transitions; report if startup is the target. Make cold/warm cache experiments separate. Do not silently subtract setup costs unless they are outside the target boundary.

Run repeated independent trials, randomize or alternate baseline/candidate order where drift matters, and isolate noisy neighbors. Save raw observations. Control frequency scaling and thermal effects where possible, but do not modify a shared system without authorization. Set timeouts and an error budget. Use realistic concurrency and include ramps, bursts, soak, and recovery when the target needs them.

## Interpretation

Report sample count, median and target percentiles, variation/interval, effect size, throughput, errors, and resource use. A percentage improvement in mean may hide worse p99. Check that useful completed work is comparable; a faster run that drops work or returns smaller results is not an improvement. Avoid excluding outliers after seeing the result; define instrumentation failures and exclusions before analysis.

Power analysis or a pilot can estimate repetitions needed. Repeated samples within one process/run are correlated and are not automatically independent experiments. A tiny standard deviation does not prove validity if the harness suppresses slow requests or the machine is in a stable but unrepresentative state. Use statistically appropriate paired methods if each baseline observation is matched to a candidate observation.

## Local command runner

`python scripts/perfkit.py bench --warmup 2 --runs 10 --timeout 20 --output baseline.json -- <argv...>` starts a fresh child for each run and includes process startup. It discards command output, executes without a shell, records raw elapsed seconds, host metadata, exit failures, and supported aggregate child CPU counters. Common credential flags are redacted in the saved argv; review other arguments before sharing the report. RSS is only a platform high-water value, not per-sample measurement. For persistent-process, request-level, or detailed resource benchmarks, use the relevant maintained tool in [the catalog](../assets/tool-catalog/tools.md).

Compare outputs with `perfkit compare baseline.json candidate.json --min-change-pct 3`. The default independent bootstrap interval is an exploratory descriptive interval for median difference; do not use it for paired samples or autocorrelated time series. See [statistical analysis](statistical-analysis.md).
