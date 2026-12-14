---
name: software-performance
description: Investigate, measure, explain, and improve software performance across algorithms, runtimes, operating systems, networks, and user interfaces. Use when diagnosing latency, throughput, resource use, scalability, capacity, or performance regressions; route database-engine internals to database-performance when that is the main problem.
---

# Software Performance Engineering

Use evidence from a representative workload to find the limiting resource or critical path, test a specific hypothesis, and decide whether an optimization is worth its correctness, complexity, and operating costs. Performance can already be sufficient; say so when the evidence supports it.

## Investigation

1. Define the user-visible or system-level symptom, target, guardrails, and acceptable trade-offs. Separate latency from throughput, service time from queueing time, and averages from tail distributions.
2. Characterize the real workload: request mix, data shape and size, arrival process, concurrency, bursts, cache state, environment, and important user segments.
3. Establish a reproducible baseline before changing code. Record versions, configuration, hardware or limits, commands, raw samples, errors, and environmental noise.
4. Check measurement validity and use the appropriate view: metrics and USE/RED for resource and service symptoms; traces for end-to-end critical paths; sampling or allocation profiles for hot code; workload-scaled benchmarks for behavior under load.
5. Form a falsifiable hypothesis about a bottleneck. Change one material variable at a time where practical. Treat a profile as evidence about sampled or instrumented cost, not proof of causation.
6. Estimate the maximum useful gain and likely trade-offs before implementing the smallest justified change. Preserve behavior, security, and reliability.
7. Repeat baseline and candidate under comparable conditions. Report distributions, uncertainty, practical effect, errors, and resource costs; reject isolated wins within measurement noise.
8. Validate correctness and regressions, document limitations, and stop when requirements are met or additional optimization has poor value.

Read only the references needed for the current problem:

- Core metrics, queues, bottlenecks, and scaling laws: [foundations](references/foundations.md).
- End-to-end investigation and evidence selection: [investigation methodology](references/investigation-methodology.md).
- Algorithms, data structures, and workload fit: [algorithms and data structures](references/algorithms-and-data-structures.md).
- Hardware counters, locality, CPU and memory behavior: [CPU and hardware](references/cpu-and-hardware.md), [memory management](references/memory-management.md).
- Contention, parallel work, scheduling, or I/O: [concurrency](references/concurrency-and-parallelism.md), [operating systems and I/O](references/operating-systems-and-io.md), [networking](references/networking.md), [caching](references/caching.md).
- Experiments, statistical claims, or regressions: [benchmarking](references/benchmarking.md), [profiling](references/profiling.md), [statistical analysis](references/statistical-analysis.md).
- Load, capacity, costs, or budgets: [load testing](references/load-testing.md), [capacity planning](references/capacity-planning.md), [resource efficiency](references/resource-efficiency.md).
- Browser or rendering performance: [web performance](references/web-performance.md).
- Runtime-specific mechanisms: [Node.js and V8](references/runtimes/nodejs-and-v8.md), [Rust and native code](references/runtimes/rust-and-native.md), [Python](references/runtimes/python.md), [JVM](references/runtimes/jvm.md), [WebAssembly](references/runtimes/webassembly.md).
- Known failure modes: [patterns and anti-patterns](assets/patterns/catalog.md).
- Diagnostic tooling and format limits: [tool catalog](assets/tool-catalog/tools.md).
- Reusable report and budget formats: [templates](assets/templates/README.md), [schemas](assets/schemas/README.md).
- Decision practice: [evaluation scenarios](evaluations/README.md).
- Source provenance and dated research notes: [SOURCES.md](SOURCES.md); [CHANGELOG.md](CHANGELOG.md).

## Local toolkit

The standard-library CLI at `scripts/perfkit.py` provides repeatable command benchmarks, statistical comparison, latency and profile analysis, memory-series analysis, capacity calculations, a bounded HTTP load generator, performance-budget checks, resource-efficiency calculations, and environment inspection. Run `python scripts/perfkit.py --help` for the supported commands, input formats, and limits. It does not install dependencies or collect credentials/environment variables.

Treat tool output as a lead for investigation, not as an automatic diagnosis. The profile parser supports folded stacks, Speedscope sampled profiles, V8 CPU profiles, and Chrome complete-duration trace events; unsupported formats must be converted with their maintained native tools or analyzed there. See the [profile format notes](references/profiling.md).

The load generator defaults to loopback addresses. Remote targets require an explicit `--allow-remote` flag, and all runs are bounded by duration, request, rate, concurrency, and timeout limits. Run load tests only against an authorized, isolated target with a safe load envelope; do not use the tool to stress production by default.

## Boundaries

Include databases, observability, distributed systems, testing, or engineering economics when they materially affect a performance investigation. Keep the work focused on the performance question: use `database-performance` for deep query/engine design, `software-observability` for continuous telemetry, `distributed-systems` for distributed correctness, `testing-and-quality` for general test strategy, and `pragmatic-engineering` for broad engineering decisions. None is a required dependency.
