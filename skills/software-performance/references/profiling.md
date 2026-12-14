# Profiling and traces

Profilers observe part of execution and perturb it. Choose a profile type to answer a specific question, capture a representative interval, and compare with the unprofiled symptom. Never infer causal impact solely from a hot stack.

## Evidence types

- **Sampling CPU profiles** periodically record the current stack. They approximate where sampled CPU time is spent; short work can be missed, sample bias/period matter, and blocked time is usually absent.
- **Instrumentation and tracing** record events/spans and can expose critical paths, blocking, and end-to-end latency. Event volume, clock alignment, missing spans, and instrumentation overhead limit conclusions.
- **Allocation profiles** identify churn by allocation site; **heap snapshots** show objects reachable at a point and retaining paths. Snapshot capture can pause or inflate memory.
- **Hardware counters** explain cycles, instructions, cache or branch behavior with platform-dependent event semantics.
- **Off-CPU/blocking profiles** help locate waits, but kernel/runtime attribution may be incomplete.

Collect one intrusive profiler at a time when tools interfere. Record sampling rate, duration, runtime/build symbols, workload, and profiler version. A profile can shift hot paths by changing JIT decisions, thread scheduling, GC, or caches.

## Supported analyzer formats

The local `perfkit profile` CLI supports:

- **Folded/collapsed stacks**: `frame;parent;leaf count` text. Counts are treated as additive sample weights; inclusive cost sums all frames in a stack and exclusive cost uses the leaf.
- **Speedscope sampled JSON**: shared frame table plus sampled stack indexes and optional weights. Evented profiles are not supported.
- **V8 CPU profile JSON** (`.cpuprofile`): nodes plus samples/timeDeltas or node hit counts. With timeDeltas, weights are in V8 profile time units (microseconds).
- **Chrome trace complete events** (`ph: "X"`): duration totals are grouped by event name. Nested spans overlap, so totals are not exclusive and do not form a call tree.

The analyzer does not parse pprof protobuf, Valgrind, JFR, Instruments, ETW, or Chrome heap-snapshot formats. Use the producer's maintained viewer/export, then convert to a documented supported representation only if semantics are preserved. For example, use `go tool pprof` to inspect a pprof profile directly; don't treat a screenshot or aggregated text table as a raw sample profile.

Inclusive/exclusive cost definitions differ by format/tool. Compare profiles only when workload, sampling, aggregation, and time window match. Inclusive percentages may sum above 100% across functions because callers and callees overlap. Results are leads for source/trace inspection, not proof that changing one function yields the same end-to-end gain.
