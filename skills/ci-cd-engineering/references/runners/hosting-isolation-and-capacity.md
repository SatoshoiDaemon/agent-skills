# Runner hosting, isolation, and capacity

## Compare total operating cost

| Dimension | Hosted runner | Self-hosted runner | Hybrid fleet |
| --- | --- | --- | --- |
| Direct compute | Plan minutes, credits, per-minute or per-vCPU rates, plus storage/network where applicable. | VM/container/bare-metal, storage, egress, idle capacity and scaling overhead. | Both ledgers and dispatch overhead. |
| Operations | Provider manages most host lifecycle; images still vary and need validation. | Provisioning, OS/image patches, agent upgrades, monitoring, capacity, network and incident response are yours. | Added policy/queue/observability complexity. |
| Startup/queue | Shared fleet may queue; image/tool availability matters. | Warm pools may reduce startup but idle and stale hosts consume resources. | Routing can improve fit but may starve lanes. |
| Isolation | Check the actual VM/container lifecycle and tenancy guarantee. | Must deliberately build and verify isolation, cleanup, credentials and network restrictions. | Put sensitive workloads in a separate, explicitly governed trust pool. |
| Best fit | Default when platform images/capabilities meet requirements. | Hardware, private network, locality, specialized runtime, or measured economics justify ownership. | Workload classes have materially different trust/capacity needs. |

Compare end-to-end cost per successful verified change, not just the provider's minute price. Include failed jobs, cache/artifact transfer, startup, unused concurrency, engineering/maintenance, security hardening, and recovery. A self-hosted queue can hide waste from a provider invoice while still burning CPU and staff time.

## Capacity and scaling

Derive required concurrency from arrival rate and service time with peak burst and queue-wait objectives. Bound max concurrency to the project's aggregate monthly budget and provider quota. Account for matrix size and multiple branches arriving together. Scale on real queue depth/demand, not a hypothetical peak that would keep machines idle indefinitely. For many short jobs, measure provisioning and teardown overhead; batching may improve economics, but ensure failure isolation and fast feedback remain adequate.

Monitor pending duration, active jobs by class, job runtime, utilization, starvation, cancellations, failure rate, host recycle rate, disk pressure, cache utilization, and billable/provider units. Keep capacity for incident fixes and release-critical paths; do not let noncritical schedules monopolize the runner pool.

## Isolation classes

Separate at least untrusted validation, trusted main-branch build, release/signing, and deployment credentials where threat model requires it. Use ephemeral environments, clean checkouts, scoped networks, nonprivileged users, bounded timeouts, immutable runner images, and cleanup verified after failures. A process/container boundary on a persistent host may not defend against kernel-level escape or host credential exposure; state the trust assumptions.

Use workload-specific queues/labels only when they enforce meaningful capability or trust distinctions. Avoid a growing taxonomy of runner classes without operational ownership. Test runner image changes as changes to the build platform, and keep an emergency recovery path if an agent fleet is compromised.

Provider-specific constraints are linked in [`../../SOURCES.md`](../../SOURCES.md#runners-deployment-and-provider-implementations). No universal per-minute price or isolation guarantee is assumed here.
