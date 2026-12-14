# Monthly CI capacity and cost model

## Three quantities that must not be conflated

- **Consumed execution minutes**: elapsed runtime of compute jobs, including failed and canceled jobs until cancellation takes effect. Sum job runtime, not the wall-clock duration of the workflow. Parallel jobs increase consumed compute while often reducing elapsed feedback time.
- **Billable CI minutes**: provider-accounted usage after applicable per-job rounding, runner/OS/resource-class multipliers, retry attempts, and provider-specific exclusions. Query or export actual usage when available; do not infer it from workflow wall time.
- **Developer-perceived time**: time from change submission to actionable feedback, including queue wait, setup, jobs on the critical path, retries, and human approval. It affects flow but is not a substitute for either compute or billing.

For self-hosted capacity, also estimate the platform's billing unit (for example vCPU-minutes, VM-hours, or bare-metal amortization), idle capacity, storage, network, operations, security, patching, monitoring, and recovery work. “Zero billed CI minutes” is not “zero cost”.

## Budget equation

The hard default authorization is **2,000 billable CI minutes per calendar month**. Define the user-approved budget before counting capacity. An estimate over 2,000 is a rejected design until it is changed or the user explicitly authorizes a higher limit. Do not trade away required security, quality, or reliability to force a pass.

For every workflow class `c` (PR, main-branch push, release/deployment, scheduled audit, manual maintenance, etc.) and job `j`, estimate initial and extra attempts independently:

```text
gross_compute_minutes = sum over c,j of
  monthly_runs[c] × jobs_per_run[c,j] × runtime_per_attempt[c,j]
  × (1 + expected_extra_attempts_per_initial[c,j])
  + expected_cancelled_runtime_minutes[c,j]

gross_billable_minutes = apply provider rounding and cost factors
  to each individual billable attempt, then sum those results
```

`expected_extra_attempts_per_initial` includes automatic retries and user reruns, and is an expected count rather than necessarily a probability (multiple retries on a failure can make it greater than 1). Canceled attempts should be counted with their expected consumed runtime and then passed through the provider's actual per-attempt rounding rules. Do not count canceled runtime twice if it is already included in the attempt-runtime estimate. If exact per-attempt billing conversion is unavailable, retain a conservative interval instead of silently assuming a multiplier of 1. Include deployment frequency separately where deployments run jobs not already counted in a commit/PR workflow. Include matrix expansion, called reusable workflows, scheduled audit frequency, release rebuilds, and manual/maintenance jobs. A reusable workflow does not make its compute free: count its jobs each time it is invoked.

```text
authorized_monthly_usage = expected_billable_usage + explicit_uncertainty_reserve
headroom = approved_limit - authorized_monthly_usage
```

The reserve is for unplanned but plausible activity (burst commits, reruns, late cancellation, incident patch releases); state how it was chosen. A forecast that fits only at mean utilization and leaves no reserve is not a robust design. Budget for peak/busy months where event rates are seasonal.

## Inputs and uncertainty

Record each input with unit, source, period, and confidence:

| Input | Minimum treatment |
| --- | --- |
| Commit and PR frequency | Separate event classes; account for push + PR overlap and merge-queue or synchronization events. |
| Deployment/release frequency | Count per target environment and service where each causes jobs. |
| Job duration | Use p50 and p90/p95 or a defensible range; include setup, checkout, dependency install, test, upload, and teardown. |
| Matrix/workflow reuse | Multiply jobs by actual matrix cardinality and workflow call path; inspect conditional jobs and reusable jobs. |
| Schedules/security | Count each cadence, including periodic scans, stale branch scans, container/image scans, and maintenance. Preserve mandated coverage. |
| Retry/cancel | Use measured rates if available; include runtime consumed before retry or cancellation stops work. Include user-initiated re-runs. |
| Provider billing | Verify current plan, runner type, OS or machine/resource class multiplier, rounding, included credits/quota, and exclusions. |
| Missing history | Provide low/base/high scenarios and label them estimates. Costs and usage unknowns are not zero. |

At minimum show **low**, **expected**, and **stress** scenarios. State which scenarios are measured, simulated, or estimated. Keep source data and assumptions so a later actual-vs-forecast review can replace estimates.

## Billing and unit caveats

Examples of incompatible provider units include rounded hosted runner minutes, OS multipliers, resource-class credits, compute minutes with cost factors, vCPU-minutes, and paid parallel-job capacity. The 2,000 limit is a normalized architectural ceiling for this skill; translate each provider's measured usage into that budget unit and separately show provider currency/infrastructure cost. Do not use a single global conversion constant without documented current evidence.

## Decision rules

1. Calculate the baseline at observed volume and execution frequency, then calculate the proposed design using the same assumptions.
2. Show critical-path latency separately from aggregate compute. Parallelizing can lower feedback delay but increase simultaneous resource consumption and cost.
3. Count conditional work only when it is actually conditionally excluded. A path filter that leaves a required check pending or misses shared dependency impacts is not a valid saving.
4. Include failure modes and mandatory periodic coverage. Moving security analysis from every commit to a schedule can change detection latency and compliance properties; document and authorize the trade-off explicitly.
5. Reject any architecture whose authorized scenario exceeds the approved cap. Rework event topology, repeated setup, selection, artifact flow, schedule, caching, or runner size while maintaining security and verification guarantees.
6. After rollout, reconcile predictions to provider usage and runtime telemetry. Update the model rather than hiding variance in a larger unexplained reserve.

Provider sources and billing-unit caveats are recorded in [`../../SOURCES.md`](../../SOURCES.md#pricing-observations).
