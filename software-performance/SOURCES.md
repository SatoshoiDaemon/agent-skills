# Sources and provenance

Research snapshot: 2026-12-13. The skill's prose, scripts, schemas, experiments, and evaluations are original syntheses. External references below are links for verification, not copied manuals. Versioned tools and runtime behavior can change; check the exact installed version before applying version-sensitive advice. Books are cited as bibliographic references and are not included in this repository.

## Agent Skill format

- [Agent Skills specification](https://agentskills.io/specification) — frontmatter, naming, resource directories, relative references, progressive disclosure, and validation guidance.

## Foundations and systems

- Brendan Gregg, *Systems Performance*, 2nd ed., Addison-Wesley, 2020. Companion material: [Systems Performance](https://www.brendangregg.com/systems-performance-2nd-edition-book.html) and [Linux performance](https://www.brendangregg.com/linuxperf.html).
- John L. Hennessy and David A. Patterson, *Computer Architecture: A Quantitative Approach*, 6th ed., Morgan Kaufmann, 2019.
- Randal E. Bryant and David R. O'Hallaron, *Computer Systems: A Programmer's Perspective*, 3rd ed., Pearson, 2015. [CS:APP site](https://csapp.cs.cmu.edu/3e/home.html).
- Remzi H. Arpaci-Dusseau and Andrea C. Arpaci-Dusseau, *Operating Systems: Three Easy Pieces*. [Open book](https://pages.cs.wisc.edu/~remzi/OSTEP/).
- Donald E. Knuth, *The Art of Computer Programming*. [Stanford publication page](https://www-cs-faculty.stanford.edu/~knuth/taocp.html).
- John D. C. Little, “A Proof for the Queuing Formula: L = λW,” *Operations Research* 9(3), 1961. [DOI](https://doi.org/10.1287/opre.9.3.383).
- Neil J. Gunther, “A General Theory of Computational Scalability Based on Rational Functions,” 2008. [arXiv](https://arxiv.org/abs/0808.1431). USL model parameters are fitted to measurements; they are not universal constants.
- Gene M. Amdahl, “Validity of the Single Processor Approach to Achieving Large Scale Computing Capabilities,” AFIPS, 1967. [DOI](https://doi.org/10.1145/1465482.1465560).
- John L. Gustafson, “Reevaluating Amdahl's Law,” *Communications of the ACM* 31(5), 1988. [DOI](https://doi.org/10.1145/42411.42415).
- Jeffrey Dean and Luiz André Barroso, “The Tail at Scale,” *Communications of the ACM* 56(2), 2013. [DOI](https://doi.org/10.1145/2408776.2408794).

## Measurement and statistics

- Georges N. Lopes et al., “An Evaluation of Open-Source Software Microbenchmark Suites for Continuous Performance Assessment,” 2017. [Chalmers record](https://research.chalmers.se/en/publication/501018).
- Tomas Kalibera and Richard E. Jones, “Rigorous Benchmarking in Reasonable Time,” ISMM 2013. [DOI](https://doi.org/10.1145/2464157.2464160). Discusses allocating repetitions to sources of uncertainty and reporting effect-size intervals.
- Andy Georges, Dries Buytaert, and Lieven Eeckhout, “Statistically Rigorous Java Performance Evaluation,” OOPSLA 2007. [Ghent University record](https://biblio.ugent.be/publication/417084).
- Gil Tene, “How NOT to Measure Latency,” QCon SF 2013. [Talk page](https://qconsf.com/sf2013/presentation/how-not-measure-latency.html). Use corrected/open-loop or coordinated-omission-aware measurements when request generation can pause behind slow responses.
- Google Benchmark, [user guide](https://github.com/google/benchmark/blob/main/docs/user_guide.md); Criterion.rs, [user guide](https://bheisler.github.io/criterion.rs/book/); pyperf, [documentation](https://pyperf.readthedocs.io/); JMH, [project](https://openjdk.org/projects/code-tools/jmh/).

## Official platform documentation

- Linux kernel: [`perf` and workload tracing](https://docs.kernel.org/admin-guide/workload-tracing.html), [perf events](https://docs.kernel.org/admin-guide/perf-security.html), [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html), and [memory management](https://docs.kernel.org/admin-guide/mm/index.html).
- Linux manual pages: [`perf-stat(1)`](https://man7.org/linux/man-pages/man1/perf-stat.1.html), [`perf-record(1)`](https://man7.org/linux/man-pages/man1/perf-record.1.html), [`epoll(7)`](https://man7.org/linux/man-pages/man7/epoll.7.html), [`io_uring(7)`](https://man7.org/linux/man-pages/man7/io_uring.7.html), and [`getrusage(2)`](https://man7.org/linux/man-pages/man2/getrusage.2.html).
- Node.js: [`perf_hooks`](https://nodejs.org/api/perf_hooks.html), [Inspector](https://nodejs.org/api/inspector.html), [event loop](https://nodejs.org/learn/asynchronous-work/event-loop-timers-and-nexttick), [blocking the event loop/worker pool](https://nodejs.org/learn/asynchronous-work/dont-block-the-event-loop), [worker threads](https://nodejs.org/api/worker_threads.html), [async context](https://nodejs.org/api/async_context.html), and [stream backpressure](https://nodejs.org/api/stream.html#readablepush).
- V8: [V8 blog](https://v8.dev/blog) and [Garbage collection](https://v8.dev/blog/trash-talk).
- Rust: [The Rust Performance Book](https://nnethercote.github.io/perf-book/), [Cargo profiles](https://doc.rust-lang.org/cargo/reference/profiles.html), and [Criterion.rs](https://bheisler.github.io/criterion.rs/book/).
- Python: [`profile`](https://docs.python.org/3/library/profile.html), [`tracemalloc`](https://docs.python.org/3/library/tracemalloc.html), [`asyncio` development guide](https://docs.python.org/3/library/asyncio-dev.html), [`threading`](https://docs.python.org/3/library/threading.html), [free-threaded Python](https://docs.python.org/3/howto/free-threading-python.html), and [`concurrent.futures`](https://docs.python.org/3/library/concurrent.futures.html).
- JVM: [JMH](https://openjdk.org/projects/code-tools/jmh/), [Java Flight Recorder](https://docs.oracle.com/en/java/javase/21/jfapi/), and [Java Mission Control](https://www.oracle.com/java/technologies/jdk-mission-control.html).
- Web: [web.dev Core Web Vitals](https://web.dev/articles/vitals), [Chrome DevTools Performance](https://developer.chrome.com/docs/devtools/performance/), and [W3C Navigation Timing](https://www.w3.org/TR/navigation-timing-2/).
- Browser streaming and UI profiling: [MDN WebSocket API](https://developer.mozilla.org/en-US/docs/Web/API/WebSockets_API) and React's [Profiler component](https://react.dev/reference/react/Profiler).
- Go diagnostics: [pprof and profiling](https://go.dev/doc/diagnostics).
- AWS Builders' Library: [timeouts, retries, and backoff](https://aws.amazon.com/builders-library/timeouts-retries-and-backoff-with-jitter/) and [avoiding overload](https://aws.amazon.com/builders-library/avoiding-insurmountable-queue-backlogs/).
- Google SRE books: [Site Reliability Engineering](https://sre.google/sre-book/table-of-contents/) and [The Site Reliability Workbook](https://sre.google/workbook/table-of-contents/).

## Cataloged tools and formats

See the [tool catalog](assets/tool-catalog/tools.md) for per-tool platforms, metrics, prerequisites, commands, formats, overhead, limitations, interpretation cautions, and official links. Canonical projects include [Speedscope](https://www.speedscope.app/), [FlameGraph](https://github.com/brendangregg/FlameGraph), [Hyperfine](https://github.com/sharkdp/hyperfine), [k6](https://grafana.com/docs/k6/latest/), [autocannon](https://github.com/mcollina/autocannon), [wrk](https://github.com/wg/wrk), [wrk2](https://github.com/giltene/wrk2), [async-profiler](https://github.com/async-profiler/async-profiler), [Valgrind](https://valgrind.org/docs/manual/manual.html), [Heaptrack](https://github.com/KDE/heaptrack), [Clinic.js](https://clinicjs.org/), [Scalene](https://github.com/plasma-umass/scalene), [py-spy](https://github.com/benfred/py-spy), and [Intel VTune Profiler](https://www.intel.com/content/www/us/en/developer/tools/oneapi/vtune-profiler.html).

## Limitations

This is a dated bibliography, not a claim that every linked page, product, or support matrix was checked for current maintenance. The tool catalog records maintenance status as verified only when a dated official release or project activity was checked; otherwise it says to verify. Models in the CLI are calculators, not workload predictors. Their outputs inherit the stated input assumptions.
