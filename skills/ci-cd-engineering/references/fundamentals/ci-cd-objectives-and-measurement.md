# CI/CD objectives and measurement

## Terms and outcomes

**Continuous integration (CI)** is a development practice: integrate small changes frequently and run automated verification so that integration defects are found close to their source. A CI server that runs only nightly does not create the practice by itself.

**Continuous delivery** keeps software in a deployable state and makes a production release available on demand with a low-risk, repeatable process. A human or policy may still authorize the production release.

**Continuous deployment** automatically releases every change that satisfies the system's required checks. It is an organizational and risk decision, not a synonym for continuous delivery. Regulated products, mobile app stores, customer coordination, or incompatible platform constraints can make continuous delivery the right outcome without automatic production deployment.

Optimize the full path from change to safe customer outcome. The pipeline should provide the fastest feedback that still verifies required properties, while preserving artifact integrity, security boundaries, recoverability, and maintainability. Passing CI does not prove production health; production smoke checks and observability close different evidence gaps.

## Design principles

1. Keep changes small and the default branch releasable. Prefer a short feedback loop and fail-fast signals.
2. Make required work explicit in a dependency graph. Run independent checks concurrently when capacity and compute economics justify it.
3. Build and validate an immutable candidate, then promote that same candidate through authorized environments.
4. Treat all code execution, including dependency scripts and pipeline configuration, as potentially hostile at its trust boundary.
5. Keep credentials, permissions, runner access, and deploy authority scoped to the minimum job that needs them.
6. Make retries, cancellation, and deployment steps idempotent or define how interrupted/partial work is repaired.
7. Optimize the system as a whole: compute, billing units, queue time, critical path, developer wait, artifact transfer, storage, and operational work.
8. Test the pipeline and its selectors, not only the application. Validate both expected and malformed pipeline configurations.
9. Prefer the simplest architecture that meets actual security, reliability, and flow requirements. A complex orchestration layer needs a specific job that native constructs cannot satisfy.

## Observe flow and reliability

Measure pipeline behavior at job/run and service/release levels. At minimum, capture:

- queue wait, startup/provisioning time, job runtime, critical-path duration, and time to actionable feedback;
- jobs executed per change, workflow/trigger class, matrix expansion, retries, reruns, and runtime burned before cancellation;
- provider-reported billed unit and multiplier separately from raw duration and infrastructure cost;
- cache hit/miss, restore/save duration, dependency install time, artifact transfer/retention, and test shard balance;
- success/failure by reason, flaky/retried test rate, selector fallback/full-suite rate, and failure detection stage;
- deployment frequency, change lead time, change failure rate, failed-deployment recovery time, deployment rework, and service reliability signals.

Use traces/logs with run/job IDs to reconstruct a slow or failed path. Avoid storing secrets, personal data, or unbounded labels in telemetry. OTel CI/CD semantic conventions are evolving; add them only after checking the declared stability level.

Use DORA measures to spot trends within a service and guide discussion. Do not use a single metric as a target that encourages harmful shortcuts. Pipeline duration is not the same as delivery lead time; DORA metrics do not tell you whether security checks are sufficient or your organization is within a cost cap. Pair them with workload-specific reliability, security, and cost constraints.

## Separate evidence classes

Label claims as measured (observed production/provider usage), simulated (generated from explicit assumptions), or estimated (forecast from inputs and intervals). A DAG critical path is a lower-bound model until queueing and resource contention are measured. A successful finite test suite is evidence for tested paths, not a proof of all correctness. A cache hit or a green smoke test provides narrow evidence only.

Read [`../cost-engineering/monthly-capacity-model.md`](../cost-engineering/monthly-capacity-model.md) before proposing a pipeline architecture. For telemetry guidance see [OpenTelemetry CI/CD conventions and DORA metrics](../../SOURCES.md#principles-delivery-and-measurement).
