# Dependency graphs, critical paths, and monorepos

## Model work as a graph

Represent each job as a node with prerequisites, execution environment, conditional predicate, estimated duration, resource class, trust level, outputs, and credentials. An edge means a semantic prerequisite or data dependency, not merely a preferred ordering. The valid execution graph is a directed acyclic graph (DAG); a cycle or an edge to a job absent from that pipeline variant is invalid unless the provider explicitly defines an optional dependency.

For one run, the ideal lower bound on feedback latency is the longest weighted path from an entry node to the required result:

```text
critical_path_minutes = max(path sum of job runtime + required transfer/queue/setup delays)
```

Aggregate compute is different:

```text
consumed_job_minutes = sum(runtime of all executed jobs, including parallel jobs)
```

The ideal DAG model omits resource contention, runner queueing, rate limits, artifact transfer, and provider startup, so its path is a lower bound. Compare it with observed runtime before claiming a realized speedup.

## Parallelism and job boundaries

Parallel jobs reduce end-to-end delay only when they can execute independently and capacity is available. Each extra job can duplicate checkout, environment provisioning, dependency installation, scan initialization, or artifact transfer. Fragment a job when separate platform/configuration/security isolation, fault ownership, scale, independent reruns, or a meaningful critical-path reduction justifies it. Consolidate work when tasks share an environment and trust boundary and fragmentation only repeats costly setup.

Use a DAG to expose true dependencies and launch independent fail-fast checks early. Avoid a long chain of stage barriers that delays unrelated checks. Avoid splitting every command into a separate job if it forces all jobs to recreate the same environment and the developer waits for the slowest fan-out branch.

## Affected-component selection

For a monorepo, map changed source/configuration to components and then follow declared dependency edges to affected dependents. Include shared libraries, build tooling, root lockfiles, CI definitions, code generators, schemas, and infrastructure dependencies. Preserve a full-suite fallback when:

- the diff base is unavailable, incomplete, too large, or ambiguous;
- change-to-component mapping or dependency graph generation fails;
- a shared/root input changes;
- the change affects test/build infrastructure or an unmodeled dependency;
- a high-risk release or policy requires broader verification.

Path selection is an optimization that needs its own correctness tests. A “no affected packages” decision should have evidence and a safe default. Scope the *work* based on component graph while keeping at least one stable required status check for merge governance.

## Trigger overlap and reusable pipelines

Enumerate event tuples (source, target, branch, PR, merge group, tag, manual, schedule) and determine when two triggers produce equivalent work for one commit. The same SHA can run under distinct event identities and permissions. Deduplicate only when run semantics and trust are equal. Keep fork validation, protected-branch validation, release verification, and deployment authorization distinct when their credentials or guarantees differ.

Reusable workflow or template boundaries should own stable policy or repeated orchestration. Count their jobs, matrix expansion, startup, and artifacts on every call. Pin mutable external workflow dependencies where the provider supports immutable revisions. Inspect inherited inputs, permissions, secrets, and trust context at call sites. Reuse does not imply cache sharing, identical environment state, or equivalent security guarantees.

## Provider-specific cautions

GitHub Actions runs jobs in parallel unless `needs` edges impose order; its path filters use bounded diff behavior and skipped workflows can leave required checks pending. GitLab `needs` can start jobs before stage barriers, but optional/missing rules must be represented deliberately. Buildkite has implicit ordering from `wait`/`block` steps and explicit dependencies; conditions can omit steps. Azure Pipelines stages/jobs carry distinct dependency and resource checks. These examples are documented by the providers in [`../../SOURCES.md`](../../SOURCES.md#provider-references); validate against current product behavior.
