# Investigation methodology

Use the least expensive evidence that can distinguish plausible causes, then deepen the investigation only where it changes the decision.

## Define and baseline

1. Write the symptom in observable terms: affected operation and population, start/end boundaries, time window, magnitude, frequency, and business/user impact.
2. Set objectives and guardrails: latency distribution, goodput, error/retry rate, resource budget, freshness, correctness, availability, and operating cost.
3. Characterize workload shape: request mix, arrival process, data size/cardinality/skew, concurrency, burstiness, cache state, background work, and client behavior.
4. Record the environment and exact versions/configuration. Include container quotas and affinity; visible host CPU and memory can overstate a container's usable capacity.
5. Establish a repeatable baseline. Preserve raw samples, successful and failed work, command lines, dataset/seed, warmup, duration, measurement boundaries, and environmental conditions.

## Localize the limiting path

Start broad: USE for CPU, memory, disk, and network; RED for endpoints or services. Then follow traces along the critical path and correlate with saturation, queue depth, and errors. A low CPU percentage with high latency often points to waiting, throttling, a single hot thread, remote dependencies, lock contention, an idle queue, or a measurement boundary problem; it does not by itself identify which one.

Choose evidence by hypothesis:

| Suspected limit | Useful next evidence |
| --- | --- |
| CPU work | CPU sampling profile, cycles/instructions, per-core usage, call counts and workload mix |
| Allocation or retention | allocation profile/rate, heap snapshots and retaining paths, GC activity, RSS over equivalent phases |
| Lock or scheduler delay | thread states, off-CPU/blocking profile, run queues, lock wait and context switches |
| Storage | queue depth, IOPS, latency, read/write pattern, page cache and filesystem/device metrics |
| Network/dependency | connect/TLS/reuse data, RTT, retransmits, bytes, request count, downstream spans and pool wait |
| Browser | field metrics by population, navigation/interaction trace, long tasks, resource waterfall, layout and paint |

Profiles reveal sampled or instrumented cost, not user impact by themselves. Sampling can miss short work and add overhead. Compare profile windows and workload boundaries to the symptom.

## Hypotheses and intervention

State each hypothesis with a predicted observable: “If repeated serialization dominates CPU, a representative CPU profile will show serializer frames and replacing repeated encodes with one bounded batch should lower CPU/request without raising p99 or memory beyond budget.” Choose one material variable where practical. Estimate the upper bound on gain using the fraction affected (Amdahl for a fixed workload), then compare engineering cost and new failure modes.

Before a risky change, preserve correctness, security and service-level behavior. Include a rollback or feature gate when the change can affect production traffic. Avoid changes whose expected savings are immaterial compared with engineering and maintenance cost.

## Validate and communicate

Re-run baseline and candidate with equivalent workload, data, software build mode, environment, warmup, load, and sample collection. Use multiple runs or sufficiently sampled time series, inspect distributions and uncertainty, and retain errors. Verify both the target metric and guardrails; look for moved bottlenecks and resource trade-offs. When evidence is inconclusive, gather more independent runs or report that the decision remains uncertain.

Report the claim, exact experiment, baseline and candidate, raw/summary metrics, uncertainty, environment, correctness checks, side effects, assumptions, and limits. Distinguish observation (“CPU fell 12%”), interpretation (“less work in this code path”), and causal claim (“the change caused a 12% reduction”) according to the strength of the design.

If objectives already have sufficient margin and no material cost or user problem exists, recommend no optimization and state what should be monitored for a future change in workload.
