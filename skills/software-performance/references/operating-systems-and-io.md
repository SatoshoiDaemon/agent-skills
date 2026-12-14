# Operating systems and I/O

System calls cross user/kernel boundaries and may validate arguments, copy data, switch context, or wait. Their cost depends on batching, cache state, device, scheduler, and system load; do not assign one universal cost to a syscall.

## I/O modes and storage

Blocking calls wait for completion. Non-blocking calls return when an operation cannot proceed immediately; polling mechanisms such as `epoll` and `kqueue` efficiently observe readiness, while asynchronous APIs submit work for later completion. Readiness does not mean a whole application request is complete. `io_uring` can reduce syscall/queue overhead for some Linux workloads, but its setup, kernel, device, and workload constraints matter.

File descriptors refer to kernel-managed resources. Buffering can combine small operations; excessive flushes or tiny writes increase overhead, while oversized buffers consume memory and can add latency. Sequential I/O benefits from read-ahead and large transfers; random I/O stresses latency, queue depth, and device IOPS. Read/write amplification counts lower-layer bytes or operations per useful byte or operation. Page cache can make repeated reads appear faster; state whether tests are warm or cold, and do not drop shared caches casually.

Memory-mapped files trade explicit read calls for page faults and mapping lifecycle. Scatter/gather I/O can combine buffers without assembling one contiguous copy. Zero-copy APIs can reduce specific copies but have platform constraints and may not reduce end-to-end work.

## Scheduling, containers, and diagnosis

The OS schedules runnable threads and processes, accounts CPU quotas, and can preempt or migrate work. Cgroups impose CPU, memory, and I/O limits. CPU throttling can cause high latency despite modest average utilization; inspect quota and throttled time. Virtualized environments add host scheduling and device virtualization. Physical, virtual, and container results are not directly comparable without resource limits and placement.

For a suspected storage bottleneck, correlate device latency, IOPS, queue depth, throughput, page faults, and application wait time. For CPU, inspect per-core use, run queue, throttling, context switches, and affinity. For memory, inspect major/minor faults, reclaim, RSS, cgroup pressure, and OOM events. Use short, bounded captures on a busy system.

Official starting points: Linux [workload tracing](https://docs.kernel.org/admin-guide/workload-tracing.html), [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html), [`epoll(7)`](https://man7.org/linux/man-pages/man7/epoll.7.html), and [`io_uring(7)`](https://man7.org/linux/man-pages/man7/io_uring.7.html). Check exact kernel/tool support.
