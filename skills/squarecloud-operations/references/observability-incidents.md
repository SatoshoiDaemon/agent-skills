# Observability and incident evidence

## Evidence sources

| Question | First-party evidence |
| --- | --- |
| Is the platform or a dependency degraded? | GET /v2/service/status, official status surface, current maintenance notices |
| Is an app running and within allocation? | GET /v2/apps/{appId}/status, dashboard/CLI status |
| What happened in the process? | Runtime logs; live following through supported CLI or MCP |
| Is resource use changing? | App/database metrics endpoints and dashboard charts; verify retention/range by plan |
| Are users receiving errors? | Edge errors, sampled edge logs, HTTP status and response headers |
| Is origin slow or edge slow? | Network performance percentiles and app logs around the same timestamps |
| Which hosts are contacted? | GET /v2/apps/{appId}/network/outbound, last 15 minutes |
| Is DNS ready? | GET /v2/apps/{appId}/network/dns and external resolver checks |
| Are there database bottlenecks? | Engine Insights, metrics, slow query/profiler tools, connection count and free storage |
| Is Square Shield acting? | Dashboard/API warnings, stop reason, system logs, current Shield notices |

Use the account's observed API shape and current contract. Never assume every plan exposes the same retention, realtime stream, per-request logs, or historical window. A documented current MCP read-only list may omit fields that REST exposes.

## Correlating a failure

1. Record UTC time, app/database ID, deployment/restart/snapshot activity, client region, and one request/correlation ID.
2. Check platform status and dependency status for the same interval.
3. Check resource status and current plan allocation.
4. Compare edge status/errors/latency with origin logs and application health.
5. Check network/DNS/TLS configuration and outbound evidence if relevant.
6. Check database state, connections, disk, and engine-specific Insights.
7. Build a short timeline. Separate observed facts from hypotheses.
8. Make one bounded change, then repeat the same health probe and compare evidence.

### Distinguishing platform and application failures

Evidence for a platform issue: provider status/maintenance incident, correlated failures across unrelated apps, failed service dependencies, provider-side errors, or consistent edge faults without application logs.

Evidence for an application issue: app is running but logs show startup exception, incorrect host/port, uncaught errors, slow handlers, excessive memory/CPU, bad release, or database authentication/query errors.

An edge 503 alone is not enough to identify the origin. The supplied Nov 13, 2026 announcement describes proxy headers/codes, but exact behavior was not independently verified in the current contract or indexed docs. Capture status, headers, body, app status, and logs. Do not treat provider proxy responses as application JSON.

## Metrics interpretation

- RAM near the configured limit can trigger intervention. Memory may include runtime, heap, native allocations, buffers, and page cache; compare repeated samples and process logs.
- CPU behavior is allocation- and plan-dependent. The current limitations page and dated Shield announcement conflict on stop thresholds; do not hard-code either threshold as current enforcement.
- Disk includes application files, logs/temp files, database files, and snapshots according to service. Identify which resource's disk is full before deleting anything.
- Network counters may be approximate or sampled. Outbound host summaries are not packet captures and may omit details.
- Historical metrics are plan- and endpoint-dependent. The Nov 16 announcement reports seven-day metrics for eligible plans; the live API docs expose 24-hour samples for smaller apps, while CLI docs say metrics require at least 512 MB. See [source conflicts](provider-changelog.md#known-conflicts-and-resolution-rules).
- Edge p50/p95/p99 may combine edge and origin time. Compare endpoint percentiles, origin logs, and representative client probes.

## Logs and secrets

Use bounded time windows and limit output. Logs may contain user data, secrets, signed URLs, auth headers, upload tokens, or database URIs. Redact before sharing or saving incident artifacts. Avoid printing all environment variables. Current MCP list_env_vars returns names/metadata, not secret values; REST environment operations may return secret-bearing values depending on route, so inspect schema and handle output as confidential.

## Alerting

Square Cloud supports provider/member email alert preferences according to workspace documentation and the Dec 5 announcement. The exact scope and alert catalog can change; verify in the dashboard/workspace contract. Do not assume native webhook, PagerDuty, Slack, or arbitrary alert destinations exist. If an external alert is required, poll supported status/metrics with rate-aware automation or forward provider notifications through a controlled integration.

Alert on user impact (availability, error rate, latency), resource saturation with time to exhaustion, database capacity, quota usage, and snapshot failures. Include a deduplication key, runbook reference, timestamps, and resource IDs without credentials.

## Incident record

Capture: UTC timeline, customer impact, affected IDs, deployment and infra changes, provider status, measured errors/latency/resource use, logs with secrets redacted, hypotheses, actions and operator, verification evidence, recovery point, and follow-up. Keep factual evidence separate from suspected cause.

## Sources

- [Troubleshooting](https://docs.squarecloud.app/en/platform/troubleshooting.md)
- [Metrics API](https://docs.squarecloud.app/en/api-reference/endpoint/apps/metrics.md)
- [Realtime events](https://docs.squarecloud.app/en/api-reference/endpoint/apps/realtime.md)
- [Edge analytics API](https://docs.squarecloud.app/en/api-reference/endpoint/apps/network/analytics.md)
- [Outbound connection API](https://docs.squarecloud.app/en/api-reference/endpoint/apps/network/outbound.md)
- [Database performance troubleshooting](https://docs.squarecloud.app/en/platform/troubleshooting/database-performance.md)
