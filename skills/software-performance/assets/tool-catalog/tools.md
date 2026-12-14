# Performance tool catalog

Catalog snapshot: 2026-12-13. Check the official page and installed version before use. “Maintenance status” records what can be verified from official project documentation/repository visibility on this snapshot date; where a current release cadence was not confirmed, it is stated as unknown rather than inferred. Overhead is workload- and configuration-dependent.

| Tool | Main use | Platform / runtime |
| --- | --- | --- |
| [Linux perf](#linux-perf) | Counters, sampling, tracepoints | Linux |
| [eBPF / bpftrace](#ebpf--bpftrace) | Kernel/user probes and aggregation | Linux |
| [Valgrind](#valgrind) | Dynamic instrumentation | Linux, macOS support varies |
| [Cachegrind](#cachegrind) | Simulated cache/branch events | Valgrind platforms |
| [Callgrind](#callgrind) | Instrumented call graph | Valgrind platforms |
| [Heaptrack](#heaptrack) | Native heap allocation | Linux |
| [FlameGraph](#flamegraph) | Folded-stack visualization | Cross-platform scripts |
| [Speedscope](#speedscope) | Interactive profile viewer | Browser / desktop builds |
| [Hyperfine](#hyperfine) | Repeated CLI command timing | Linux, macOS, Windows |
| [Criterion.rs](#criterionrs) | Rust microbenchmarking | Rust targets |
| [pyperf](#pyperf) | Python benchmarking | Python platforms |
| [py-spy](#py-spy) | External Python sampling | Linux, macOS, Windows support varies |
| [Scalene](#scalene) | Python CPU/memory/copy profiling | Supported Python platforms |
| [Node.js Inspector](#nodejs-inspector) | V8 CPU/heap profiles | Node.js |
| [Clinic.js](#clinicjs) | Node.js diagnosis/profiling | Node.js |
| [Chrome DevTools](#chrome-devtools) | Browser traces | Chromium browsers |
| [Lighthouse](#lighthouse) | Lab web audits | Chromium / Node.js |
| [k6](#k6) | Scripted load tests | Linux, macOS, Windows, containers |
| [autocannon](#autocannon) | HTTP load generation | Node.js |
| [wrk](#wrk) | HTTP load generation | Unix-like systems |
| [wrk2](#wrk2) | Constant-throughput HTTP load | Unix-like systems |
| [JMH](#jmh) | JVM microbenchmarking | JVM |
| [async-profiler](#async-profiler) | JVM CPU/alloc/lock profiling | Linux, macOS, Windows support varies |
| [pprof](#pprof) | Go profile analysis | Go toolchain |
| [Intel VTune](#intel-vtune-profiler) | CPU, memory, threading analysis | Supported Intel/other x86 systems |
| [Instruments](#instruments) | macOS/iOS profiling | Apple platforms |
| [Windows Performance Toolkit](#windows-performance-toolkit) | ETW capture and trace analysis | Windows |
| [PerfView](#perfview) | .NET/ETW tracing | Windows |

## Linux perf

- **Purpose:** Hardware/software counters, sampled CPU call stacks, tracepoints, and system-wide views.
- **Platforms/runtimes:** Linux kernel with `perf` userspace tool; symbols and event support vary by architecture/kernel.
- **Metrics:** Cycles, instructions, IPC, cache/branch events, task/scheduler events, sampled stacks.
- **Prerequisites:** `perf` installed; kernel permission via `perf_event_paranoid`, CAP_PERFMON/root, symbols/debug info, and supported PMU events.
- **Example:** `perf stat -d -- ./app`; `perf record -g -- ./app && perf report`.
- **Output:** Counter report or `perf.data`; export/visualize with supported tooling.
- **Overhead:** Counting is often low; sampling/stack unwinding and system-wide capture add overhead. Measure overhead on the target.
- **Limits/interpretation:** Virtualization, multiplexed counters, missing symbols, permissions, and event definitions affect results. Counters are clues, not direct source-level causality.
- **Maintenance:** Shipped with/alongside Linux tooling; version and kernel compatibility matter. [Official kernel docs](https://docs.kernel.org/admin-guide/workload-tracing.html).

## eBPF / bpftrace

- **Purpose:** Dynamic kernel and user-space tracing with aggregation near the source.
- **Platforms/runtimes:** Linux with compatible BPF features, kernel headers/BTF as needed, and bpftrace.
- **Metrics:** Latency histograms, syscall/block events, stack samples, counts, and custom probes.
- **Prerequisites:** Kernel support and privileges/policy for BPF; symbols and probe points appropriate to the target.
- **Example:** `sudo bpftrace -e 'profile:hz:49 { @[ustack] = count(); }'` for a short local CPU stack sample.
- **Output:** Aggregated maps, histograms, or event streams; often folded stacks can be exported.
- **Overhead:** Depends on event frequency and probe actions; high-frequency per-event printing can overwhelm a system.
- **Limits/interpretation:** Kernel versions, verifier constraints, missing symbols, container namespaces, and probe placement matter. Start with short captures and aggregate instead of printing every event.
- **Maintenance:** [bpftrace documentation](https://bpftrace.org/docs/); confirm release and kernel compatibility.

## Valgrind

- **Purpose:** Dynamic binary instrumentation suite for memory errors and profiling tools.
- **Platforms/runtimes:** Primarily Linux; architecture/OS support varies by Valgrind release.
- **Metrics:** Depends on tool: memory correctness, instruction counts, simulated cache behavior, or call graphs.
- **Prerequisites:** Compatible binary/debug symbols; native executable; Valgrind installation.
- **Example:** `valgrind --tool=memcheck -- ./app`; choose the correct tool for the question.
- **Output:** Text reports and tool-specific files.
- **Overhead:** Often very high because execution is instrumented; do not use its wall time as production latency.
- **Limits/interpretation:** Runtime/library compatibility and instrumentation change scheduling and memory behavior. Use it for attribution/mechanism, then validate with a production-like profiler.
- **Maintenance:** [Official manual](https://valgrind.org/docs/manual/manual.html); check current platform support.

## Cachegrind

- **Purpose:** Simulate instruction/data cache and branch-prediction events for instrumented native code.
- **Platforms/runtimes:** Valgrind-supported native binaries.
- **Metrics:** Simulated instruction references, cache misses, branch instructions/mispredictions.
- **Prerequisites:** Valgrind, symbols, reproducible command and workload.
- **Example:** `valgrind --tool=cachegrind -- ./app`; inspect using `cg_annotate cachegrind.out.*`.
- **Output:** `cachegrind.out` plus annotated source reports.
- **Overhead:** Very high; simulated counts are not elapsed hardware cycles.
- **Limits/interpretation:** Cache model differs from actual modern CPU, prefetchers, coherence, NUMA and real concurrency. Use for comparative code-path exploration only.
- **Maintenance:** Part of Valgrind; [Cachegrind manual](https://valgrind.org/docs/manual/cg-manual.html).

## Callgrind

- **Purpose:** Instrumented call graph and event attribution, often with optional cache simulation.
- **Platforms/runtimes:** Valgrind-supported native binaries.
- **Metrics:** Calls, instruction/event costs, inclusive/exclusive costs, caller/callee relationships.
- **Prerequisites:** Valgrind and debug symbols; optionally use client requests to delimit a region.
- **Example:** `valgrind --tool=callgrind -- ./app`; open output in KCachegrind/qcachegrind.
- **Output:** Callgrind profile file.
- **Overhead:** Very high and may change execution order/timing substantially.
- **Limits/interpretation:** Instrumented event counts are not wall latency; dynamic loading/symbols and workload shape matter. Confirm candidates in a lower-overhead profiler.
- **Maintenance:** Part of Valgrind; [Callgrind manual](https://valgrind.org/docs/manual/cl-manual.html).

## Heaptrack

- **Purpose:** Attribute native heap allocations and retained memory to call stacks.
- **Platforms/runtimes:** Linux native applications; language/runtime integration varies.
- **Metrics:** Allocation counts/bytes, peak/temporary allocation, allocation call stacks.
- **Prerequisites:** Heaptrack installed, native symbols where available, permission to attach/run.
- **Example:** `heaptrack ./app`; inspect the resulting file with `heaptrack_gui`.
- **Output:** Heaptrack data file and GUI/report views.
- **Overhead:** Allocation interception and stack collection can be material; measure on representative but safe workloads.
- **Limits/interpretation:** Does not represent all managed-runtime or kernel memory; allocator changes and symbol quality affect attribution. Allocation bytes are not equivalent to live RSS.
- **Maintenance:** [Official project](https://github.com/KDE/heaptrack); verify current release and supported platforms.

## FlameGraph

- **Purpose:** Convert sampled/folded stacks into interactive SVG flame graphs.
- **Platforms/runtimes:** Perl scripts run on many platforms; depends on input stack collection.
- **Metrics:** Visualizes sample weights, stack ancestry, and relative width.
- **Prerequisites:** Folded stacks from a profiler such as `perf`, DTrace, or async-profiler.
- **Example:** `stackcollapse-perf.pl perf.script | flamegraph.pl > profile.svg`.
- **Output:** SVG; different scripts support differential and other views.
- **Overhead:** Visualization adds none; the upstream sampler does.
- **Limits/interpretation:** Width represents input sample weight, not exclusive latency by default. Missing symbols and mixed intervals distort shape; inspect original profile and workload.
- **Maintenance:** [Brendan Gregg's official repository](https://github.com/brendangregg/FlameGraph); check script version.

## Speedscope

- **Purpose:** Interactive exploration and comparison of sampled/evented stack profiles.
- **Platforms/runtimes:** Browser or desktop application; imports supported profile formats.
- **Metrics:** Stack time/sample weight, frame ancestry, relative focus and comparison.
- **Prerequisites:** Exported profile; no collector required.
- **Example:** Open a `.speedscope.json` profile in the [web app](https://www.speedscope.app/) or a local build.
- **Output:** Interactive visualization; export support depends on version.
- **Overhead:** Viewer adds no collection overhead; profile producer does.
- **Limits/interpretation:** Format conversion can lose units, weights, or metadata. The bundled analyzer handles sampled JSON only, not evented profiles.
- **Maintenance:** [Official repository](https://github.com/jlfwong/speedscope); confirm current app/schema behavior.

## Hyperfine

- **Purpose:** Repeated benchmarking of command-line programs with warmup, parameterization, and statistical summaries.
- **Platforms/runtimes:** Linux, macOS, Windows; arbitrary executables.
- **Metrics:** Wall time, distribution/summary across runs, optional command output/export.
- **Prerequisites:** Installed Hyperfine and a repeatable command; control external state yourself.
- **Example:** `hyperfine --warmup 3 --runs 10 './app --input fixture.json'`.
- **Output:** Human report and JSON/CSV exporters depending on version.
- **Overhead:** Process startup and shell/command launch are included; profiler overhead is absent unless separately attached.
- **Limits/interpretation:** Shell expansion, caches, build/JIT warmup, and command side effects can bias results. Use a persistent-process harness for request-level work.
- **Maintenance:** [Official repository](https://github.com/sharkdp/hyperfine); check installed release/export flags.

## Criterion.rs

- **Purpose:** Statistical Rust benchmarking for functions and microbenchmarks.
- **Platforms/runtimes:** Rust targets supported by the library/toolchain.
- **Metrics:** Iteration time, distributions, estimates, comparisons and regression reports.
- **Prerequisites:** Rust/Cargo and a benchmark target configured with Criterion.
- **Example:** `cargo bench`; see the [user guide](https://bheisler.github.io/criterion.rs/book/).
- **Output:** Console and HTML reports with raw benchmark data.
- **Overhead:** Harness overhead is mitigated but not zero; benchmark setup, black-boxing, optimizer behavior and machine noise still matter.
- **Limits/interpretation:** Microbenchmark scope; whole-system effects and correlated trials need separate validation.
- **Maintenance:** [Official repository](https://github.com/criterion-rs/criterion.rs); check compatible crate/toolchain versions.

## pyperf

- **Purpose:** Reliable Python microbenchmarks with calibration, worker processes, metadata, and system tuning guidance.
- **Platforms/runtimes:** CPython environments supported by pyperf.
- **Metrics:** Benchmark timing distributions, stability checks, metadata.
- **Prerequisites:** Python and pyperf; CPU frequency/isolation control may require privileges and platform tools.
- **Example:** `python -m pyperf timeit 'sum(range(1000))'` or use its runner API.
- **Output:** JSON benchmark suite and comparison reports.
- **Overhead:** Worker startup and calibration are part of harness; actual code timing overhead is low but measurement noise remains.
- **Limits/interpretation:** System tuning can alter a shared host; isolate first. Python version, build, GC, and CPU affect results.
- **Maintenance:** [Official documentation](https://pyperf.readthedocs.io/) and [repository](https://github.com/psf/pyperf); confirm current interpreter support.

## py-spy

- **Purpose:** External sampling profiler for Python without instrumenting application source.
- **Platforms/runtimes:** Linux, macOS and Windows support depends on runtime/permissions.
- **Metrics:** Sampled Python/native stacks, top, flame graph, speedscope output.
- **Prerequisites:** Compatible py-spy/Python, process permissions, symbols for native frames as needed.
- **Example:** `py-spy record -o profile.svg -- python app.py` or attach with PID after authorization.
- **Output:** SVG, Speedscope or raw profile depending on command.
- **Overhead:** Sampling adds overhead; attach permissions and rate affect it.
- **Limits/interpretation:** Sampling can miss short work; native extensions, free-threaded builds, and OS security restrictions affect visibility.
- **Maintenance:** [Official repository](https://github.com/benfred/py-spy); verify release compatibility with the target Python build.

## Scalene

- **Purpose:** Python CPU, memory/allocation, and copy profiling with line-oriented views.
- **Platforms/runtimes:** Supported CPython and OS combinations listed by project.
- **Metrics:** Python/native CPU attribution, memory growth/allocation, copy volume, GPU metrics where supported.
- **Prerequisites:** Install compatible Scalene version; run a representative script.
- **Example:** `scalene app.py`.
- **Output:** Terminal/HTML/JSON reports depending on version.
- **Overhead:** Instrumentation and sampling can change workload behavior; validate selected hot spots with a second method.
- **Limits/interpretation:** Language/runtime/platform features vary; line attribution is not proof of causality.
- **Maintenance:** [Official repository](https://github.com/plasma-umass/scalene); check release status and Python support before adoption.

## Node.js Inspector

- **Purpose:** V8 CPU profiles, heap snapshots, allocation sampling, and runtime inspection.
- **Platforms/runtimes:** Node.js versions with the documented Inspector/V8 protocol.
- **Metrics:** CPU samples, heap object graph/retainers, runtime events and event-loop metrics via `perf_hooks`.
- **Prerequisites:** Node.js; attach/start Inspector only on a trusted local environment and protect the debugging endpoint.
- **Example:** `node --cpu-prof --cpu-prof-dir=profiles app.js`; programmatic `node:inspector` can delimit work.
- **Output:** `.cpuprofile`, `.heapsnapshot`, and protocol events.
- **Overhead:** Sampling is workload dependent; heap snapshots can pause and use substantial memory.
- **Limits/interpretation:** Do not expose Inspector ports publicly; profile build/runtime configuration must match the target.
- **Maintenance:** [Official Node.js Inspector docs](https://nodejs.org/api/inspector.html); protocol and flags vary by Node/V8 version.

## Clinic.js

- **Purpose:** Node.js diagnostic wrappers for CPU, event loop, and system behavior.
- **Platforms/runtimes:** Node.js versions supported by the chosen Clinic package.
- **Metrics:** Doctor/Flame/Bubbleprof views include CPU, event-loop, and async activity.
- **Prerequisites:** Install the relevant package; use a reproducible command and bounded workload.
- **Example:** `clinic flame -- node app.js`.
- **Output:** HTML/visual reports and profile artifacts.
- **Overhead:** Instrumentation and collection may change timing; measure under controlled test conditions.
- **Limits/interpretation:** Compatibility can lag new Node releases; reports summarize observed behavior, not a causal diagnosis.
- **Maintenance:** [Official project site](https://clinicjs.org/) and [repository](https://github.com/clinicjs/node-clinic); recent maintenance cadence is not asserted here—verify before relying on it.

## Chrome DevTools

- **Purpose:** Record and analyze browser main-thread, rendering, network and interaction traces.
- **Platforms/runtimes:** Chromium-based browser and web content.
- **Metrics:** Tasks, scripting, style/layout, paint, frames, network events, memory and interaction tracks.
- **Prerequisites:** Browser DevTools, reproducible page/device/network conditions; remote debugging requires a trusted connection.
- **Example:** Performance panel > Record > reproduce one scenario > stop; save trace for review.
- **Output:** Trace JSON and interactive timeline.
- **Overhead:** Trace categories and detailed instrumentation add CPU/memory; capture only needed events.
- **Limits/interpretation:** Desktop lab data does not represent all mobile users; trace tasks and field metric boundaries differ.
- **Maintenance:** [Chrome Developers Performance docs](https://developer.chrome.com/docs/devtools/performance/); UI and trace schema evolve with Chrome.

## Lighthouse

- **Purpose:** Repeatable lab audits for page loading, accessibility/SEO and performance diagnostics.
- **Platforms/runtimes:** Chromium; CLI via Node.js or Chrome DevTools/PageSpeed workflows.
- **Metrics:** Lab approximations including LCP, CLS, speed index, blocking time, audits and opportunities.
- **Prerequisites:** Controlled URL/build, Chrome, Lighthouse; CLI or DevTools.
- **Example:** `npx lighthouse http://localhost:3000/ --output=json --output-path=report.json`.
- **Output:** JSON/HTML report.
- **Overhead:** Lighthouse drives browser instrumentation and simulated conditions; it is not a passive field measurement.
- **Limits/interpretation:** Scores and lab metrics vary by version/device/network settings; do not equate score with field p75 or INP.
- **Maintenance:** [Official Lighthouse documentation](https://developer.chrome.com/docs/lighthouse/overview/) and [repository](https://github.com/GoogleChrome/lighthouse).

## k6

- **Purpose:** Scripted HTTP and protocol load testing with scenarios, checks, thresholds, and ramp profiles.
- **Platforms/runtimes:** Native CLI, containers, and supported cloud execution; JavaScript test scripts.
- **Metrics:** Request duration distributions, rates, checks, errors, iterations, VUs, dropped iterations and system tags.
- **Prerequisites:** Install k6 and model a safe, authorized target/workload. Set duration, rate, VUs, and threshold bounds.
- **Example:** `k6 run --vus 10 --duration 30s script.js` against an authorized test environment.
- **Output:** Console summaries and configurable JSON/CSV/metrics outputs.
- **Overhead:** Load generation consumes client CPU/network; distributed load introduces coordination and clock issues.
- **Limits/interpretation:** VUs are not the same as fixed arrival rate; scenario/executor choice matters. Validate generator saturation and dropped iterations.
- **Maintenance:** [Official Grafana k6 docs](https://grafana.com/docs/k6/latest/); version scripts and extensions.

## autocannon

- **Purpose:** Node.js HTTP/1.1 benchmarking/load generation.
- **Platforms/runtimes:** Node.js and supported OS networking stack.
- **Metrics:** Latency histograms, throughput, errors, connections and response status.
- **Prerequisites:** Node.js; explicit connection, duration, pipelining, and target limits.
- **Example:** `autocannon -c 10 -d 10 http://127.0.0.1:3000/` on a local test service.
- **Output:** Console histogram/summary; programmatic API can emit structured results.
- **Overhead:** Client CPU, sockets, and event loop affect generator capacity.
- **Limits/interpretation:** HTTP behavior, pipelining, keep-alive, and client version matter; not suitable as a distributed browser workload model.
- **Maintenance:** [Official repository](https://github.com/mcollina/autocannon); verify current Node support.

## wrk

- **Purpose:** High-throughput HTTP benchmarking with native client threads/connections and Lua scripting.
- **Platforms/runtimes:** Unix-like systems; build dependencies vary.
- **Metrics:** Requests/s, latency distribution, transfer rate, errors.
- **Prerequisites:** Build/install wrk; choose threads/connections/duration within safe limits.
- **Example:** `wrk -t2 -c10 -d10s http://127.0.0.1:8080/`.
- **Output:** Text summary and latency distribution.
- **Overhead:** Client-side eventing, TLS, and Lua scripts consume resources.
- **Limits/interpretation:** Closed-loop behavior can omit arrivals during stalls; check connection behavior and client saturation.
- **Maintenance:** [Official repository](https://github.com/wg/wrk); verify platform and release cadence.

## wrk2

- **Purpose:** wrk-derived load generator designed for constant-throughput scheduling to reduce coordinated omission.
- **Platforms/runtimes:** Unix-like systems; compiled binary.
- **Metrics:** Offered rate, latency distribution, throughput and errors.
- **Prerequisites:** Build wrk2; configure rate, concurrency and duration carefully.
- **Example:** `wrk -R100 -c10 -d30s http://127.0.0.1:8080/` in an authorized test environment.
- **Output:** Text latency/throughput summary.
- **Overhead:** Constant arrival scheduling and connection limits consume client resources; ensure generator can sustain target rate.
- **Limits/interpretation:** The fork's behavior and corrected scheduling assumptions must be checked against version; inspect dropped/late work and response semantics.
- **Maintenance:** [Official repository](https://github.com/giltene/wrk2); maintenance cadence should be verified before new adoption.

## JMH

- **Purpose:** JVM microbenchmark harness controlling forks, warmup, measurement iterations and compiler effects.
- **Platforms/runtimes:** JVM versions supported by the JMH release.
- **Metrics:** Operation time/throughput and optional profilers/counters.
- **Prerequisites:** JDK, Maven/Gradle or generated benchmark project; annotate benchmark state/methods correctly.
- **Example:** `java -jar target/benchmarks.jar -wi 5 -i 10 -f 3` with workload-appropriate parameters.
- **Output:** Console and machine-readable formats.
- **Overhead:** Harness overhead is designed to be controlled but warmup/forking still costs time; profiler plugins add overhead.
- **Limits/interpretation:** Microbenchmark only; avoid constant folding/dead-code elimination and validate application behavior separately.
- **Maintenance:** [OpenJDK JMH project](https://openjdk.org/projects/code-tools/jmh/); check JDK/toolchain compatibility.

## async-profiler

- **Purpose:** Low-overhead JVM sampling for CPU, allocations, locks, native methods and wall-clock time.
- **Platforms/runtimes:** Linux, macOS, Windows support depends on OS, JVM, kernel and profiling mode.
- **Metrics:** Sampled stack weights, allocation/lock events, CPU and wall-clock profiles.
- **Prerequisites:** Compatible JVM, permissions, symbols; kernel perf events or async-profiler engine availability.
- **Example:** `asprof -d 30 -f profile.html <pid>` after confirming target and authorization.
- **Output:** Flame graph HTML, JFR, collapsed stacks, and other formats.
- **Overhead:** Usually sampling-oriented but event mode/rate and stack depth matter; benchmark the profiler itself.
- **Limits/interpretation:** Permissions, container namespaces, native symbols, and JVM version affect coverage; wall vs CPU profiles answer different questions.
- **Maintenance:** [Official repository](https://github.com/async-profiler/async-profiler); use releases compatible with the JVM and OS.

## pprof

- **Purpose:** Collect, filter, compare, and visualize Go CPU/heap/block/mutex profiles.
- **Platforms/runtimes:** Go runtime/toolchain and compatible pprof profile producers.
- **Metrics:** CPU samples, allocation/in-use heap, blocking and contention profiles.
- **Prerequisites:** Go build/profile instrumentation or pprof endpoint; protect diagnostic endpoints.
- **Example:** `go tool pprof ./app cpu.prof`, then use `top`, `list`, or `web`.
- **Output:** Interactive CLI, graph, callgrind, flame graph, and web views.
- **Overhead:** CPU and memory profile sampling affects the target; sampling rates and endpoints matter.
- **Limits/interpretation:** Profiles are sampled; memory profiles can represent allocation or in-use bytes with different sampling. Multiple profiles can interfere.
- **Maintenance:** [Official Go diagnostics](https://go.dev/doc/diagnostics) and `go tool pprof` docs; version with Go toolchain.

## Intel VTune Profiler

- **Purpose:** Deep CPU microarchitecture, threading, memory, GPU and platform analysis.
- **Platforms/runtimes:** Supported Intel CPUs/GPUs and selected other architectures/features listed by Intel; OS availability varies.
- **Metrics:** Hotspots, CPU utilization, memory access, bandwidth, threading, vectorization and hardware events.
- **Prerequisites:** VTune installation/license terms, compatible driver/kernel/perf permissions and symbols.
- **Example:** GUI: create a Hotspots analysis on a reproducible target; CLI syntax varies by release.
- **Output:** Result directories and interactive reports.
- **Overhead:** Collection mode/event set changes overhead; hardware event sampling and instrumentation modes differ.
- **Limits/interpretation:** Hardware-specific metrics and support matrix change; do not compare absolute counters across incompatible CPUs.
- **Maintenance:** [Official Intel VTune page](https://www.intel.com/content/www/us/en/developer/tools/oneapi/vtune-profiler.html); check release/platform matrix.

## Instruments

- **Purpose:** Apple platform time, allocation, leaks, energy, rendering, and system trace analysis.
- **Platforms/runtimes:** macOS, iOS, iPadOS and Apple development targets supported by Xcode.
- **Metrics:** Time Profiler samples, Allocations, Leaks, Energy, signposts and subsystem-specific tracks.
- **Prerequisites:** Xcode/Instruments, symbols, signed/authorized target device where needed.
- **Example:** Choose Time Profiler or Allocations, select an app/process, record one bounded scenario.
- **Output:** Instruments trace document with symbolized timeline/call trees.
- **Overhead:** Instrument choice and device affect CPU, energy, memory, and scheduling; profile on target hardware.
- **Limits/interpretation:** Simulator differs from physical device; symbolication, OS version, privacy restrictions, and trace categories matter.
- **Maintenance:** [Apple Instruments documentation](https://developer.apple.com/tutorials/instruments); ships with Xcode, whose version determines templates/features.

## Windows Performance Toolkit

- **Purpose:** ETW capture and analysis of CPU, scheduling, storage, networking, memory, and application events.
- **Platforms/runtimes:** Windows 10/11 and supported Windows Server releases with Windows ADK/WPA.
- **Metrics:** CPU sampling, context switches, disk/network activity, DPC/ISR, process/thread, and custom ETW events.
- **Prerequisites:** Windows Performance Recorder/Analyzer installed; administrative permission may be needed for some profiles.
- **Example:** Start a bounded WPR General profile through WPR UI/CLI, reproduce, stop, open ETL in WPA.
- **Output:** ETL trace and WPA tables/graphs.
- **Overhead:** Depends on enabled providers, stack walking, buffers, and capture duration.
- **Limits/interpretation:** Symbols, providers, OS build and storage path affect results; large traces need filtering and short capture windows.
- **Maintenance:** [Microsoft WPT documentation](https://learn.microsoft.com/windows-hardware/test/wpt/); packaged with Windows ADK.

## PerfView

- **Purpose:** .NET CLR and ETW CPU, GC, allocation, thread-time, and stack analysis.
- **Platforms/runtimes:** Primarily Windows; .NET and symbol support varies.
- **Metrics:** CPU samples, GC events, allocations, heap and thread time.
- **Prerequisites:** PerfView, ETW permissions, symbols, .NET runtime events.
- **Example:** Collect a short CPU/GC trace with PerfView UI, then inspect call trees and GCStats.
- **Output:** ETL/PerfView data with interactive stack views.
- **Overhead:** Sampling/ETW provider selection and stack collection add cost; capture only needed events.
- **Limits/interpretation:** ETW and runtime version matter; GC event volume and missing symbols distort conclusions.
- **Maintenance:** [Official Microsoft PerfView repository](https://github.com/microsoft/perfview); check current releases and .NET support.
