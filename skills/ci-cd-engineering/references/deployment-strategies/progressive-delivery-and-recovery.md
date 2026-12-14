# Progressive delivery and recovery

## Select a rollout strategy from workload constraints

| Strategy | Shape | Benefits | Costs and failure cases |
| --- | --- | --- | --- |
| Recreate / all-at-once | Replace the old deployment before or in one step with the new one. | Simple; may fit maintenance windows or incompatible versions. | Downtime or a large blast radius; recovery may require redeploying old version. |
| Rolling | Replace instances gradually while old and new versions coexist temporarily. | Incremental capacity turnover; often uses existing platform primitives. | Mixed-version compatibility, readiness, capacity headroom, and rollback behavior must be designed. |
| Blue/green | Prepare a second environment and switch traffic after verification. | Fast traffic reversal while the old environment remains available. | Temporary duplicate capacity and state/data compatibility; switch control can fail. |
| Canary | Send limited traffic/instances to the new version, evaluate health, then expand. | Limits initial blast radius and provides production evidence. | Requires representative traffic, measurable stop criteria, observability, and time to bake; rollout automation can advance on misleading signals. |
| Shadow | Duplicate relevant input to a candidate while serving responses from the stable version. | Observe candidate behavior without exposing users to its output. | Extra compute/data handling, side effects must be suppressed, and shadow traffic may not represent user-visible behavior. |

Rolling/Recreate are native Kubernetes Deployment strategies. Blue/green and canary often require traffic-routing or progressive-delivery control beyond the base deployment object. Product documentation describes specific implementations; do not assume the strategy name guarantees health evaluation or rollback.

## Promotion gates and feature flags

Treat build and deploy as separate decisions. Build once; test and attest a candidate; deploy the same immutable artifact to a lower environment; run focused smoke/contract checks; then promote under protected environment policy and health criteria. Smoke tests establish narrow deployment/liveness evidence, not complete correctness or security.

Use feature flags when separating code deployment from feature exposure is useful and the owning team can manage flag lifecycle, authorization, fallback behavior, telemetry, and removal. A feature flag is not a substitute for safe deployment, access control, or tests. Roll out to cohorts only with a defined metric, stop condition, and fallback action.

Database schema/data changes often outlive application versions. Prefer expand/contract sequences where old and new application versions can safely run during migration: add compatible structures, deploy dual-compatible code, backfill/verify, switch reads/writes, then remove old structures in a later release. Test recovery and operational load for backfills; an application rollback may not reverse a destructive data migration.

## Rollback and roll-forward

Define the trigger, decision authority, action, expected recovery time, verification signal, and data consequences before deployment. A rollback can restore old software only if schema, external APIs, queued messages, and persisted state remain compatible. A roll-forward hotfix may be safer if new data cannot be read by old code. Stop progressive rollout when signals breach declared thresholds; distinguish deployment failure from service incident and preserve audit evidence.

Keep deployment serialization scoped to the shared mutable target. Concurrency control avoids colliding releases but can queue work; canceling a prior deployment is safe only when cancellation is idempotent and leaves the environment in a known state. A workflow cancellation does not guarantee remote deployment rollback.

See [Kubernetes and AWS rollout sources](../../SOURCES.md#runners-deployment-and-provider-implementations) and [OpenGitOps/OpenFeature](../../SOURCES.md#runners-deployment-and-provider-implementations).
