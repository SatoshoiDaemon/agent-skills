# Networking, domains, and scaling

## Inbound web traffic

Websites/APIs require SUBDOMAIN on their first upload and must listen on 0.0.0.0:80. Square Cloud's edge provides public HTTPS/TLS termination, managed certificate renewal for verified domains, CDN/WAF/DDoS filtering, and routes HTTP to the app. A bot/worker without SUBDOMAIN has no website ingress.

The official site docs describe Cloudflare as the web edge. Custom domains require Standard or higher. Retrieve the resource-specific TXT/CNAME records from the dashboard, CLI, or GET /v2/apps/{appId}/network/dns rather than copying old DNS values. Current CLI includes app network dns and reports whether required public DNS is ready; optional records may not block readiness. Confirm DNS at authoritative/public resolvers and verify certificate and HTTPS after propagation.

Edge caching varies by content and service. Use explicit cache headers where the service honors them, immutable versioned asset names for long-lived public assets, and the app cache-purge operation for Square Cloud app domains when necessary. Purge is a cache invalidation action; it does not fix origin behavior. Verify cache headers/edge response after purging. Blob's public CDN and app website edge are distinct services.

## Proxy behavior and forwarded visitor IP

The user-supplied November 13, 2026 announcement reports that unavailable origins return HTTP 503 instead of 408; proxy errors carry X-Square-Error and Cache-Control: no-store; reported codes are APP_OFFLINE, APP_TIMEOUT, APP_ERROR, and APP_NOT_FOUND. It also reports WebSocket/SSE support, trusted forwarded visitor-IP handling, restricted direct-origin access, and capacity up to 10,000 concurrent WebSocket/SSE connections per app.

The current indexed docs, current REST contract, and inspected proxy repository did not independently confirm those exact headers, codes, trust rules, or capacity. Treat them as dated provider-reported behavior from the supplied announcement. If the header is present, record it as evidence; do not hard-code its presence. Never trust client-supplied X-Forwarded-For from arbitrary peers. Only accept visitor-IP metadata after confirming the actual edge header and that the request came from the trusted Square Cloud edge. The announced 10,000 connection figure is not an application-level performance guarantee.

For proxy errors, compare the actual response status/headers with app status, logs, service status, DNS, listener address/port, and origin latency. See the HTTP 503 runbook in [runbooks](runbooks.md#http-503-and-proxy-errors).

## Native load balancer

Square Cloud balances one custom domain by attaching it to multiple website applications. The edge uses round-robin and skips an application that is offline. It is not a separate VM/load-balancer instance.

| Plan at research baseline | Apps per custom domain |
| --- | ---: |
| Standard | 2 |
| Pro | 5 |
| Enterprise | 10 |
| Hobby | Custom domains unavailable |

Plan entitlements can change. Confirm the current account plan and GET /v2/apps/load-balancers response before planning capacity.

Important behavior:

- No sticky sessions; any request may reach any app. Keep sessions, caches, and job state in shared storage.
- An offline/refused connection can be retried against another member, including POST according to current docs. If the origin timed out, only GET/HEAD requests are replayed; POST returns an error for the client to handle. Make application writes idempotent where practical.
- There is no autoscaling. Add/remove application members explicitly.
- Update one app at a time so healthy members continue serving while one restarts.
- Scheduled work runs once per application. Use a database lock/leader or run the job from one chosen worker.
- Each app needs the same code, compatible config/env, shared database, and shared Blob assets. App-local files and in-memory state are not shared.
- Failover is not an HA guarantee for the database, job queue, external API, or the application itself.

## Scaling decisions

| Signal / need | Square Cloud-native response | Application design |
| --- | --- | --- |
| One app needs more memory or CPU | Raise app MEMORY within shared plan headroom; CPU allocation is tied to RAM. | Profile memory/CPU first; reduce caches/workers or move work out of process where useful. |
| More web request capacity | Add another website app to the custom-domain balancer within the plan limit. | Make app stateless; share session/database/cache/files; stagger deploys. |
| More background throughput | Run another worker app if queue/locking design supports it. | Use a durable queue and idempotent jobs; prevent duplicate schedulers and distributed lock expiry races. |
| More database throughput | Inspect engine metrics/Insights, pool connections, optimize queries/indexes, then resize within plan budget. | Pool per process; do not multiply connection pools blindly. Native DB replicas/pooler are not documented. |
| Long-lived connections | Validate WebSocket/SSE behavior with real clients and observe app CPU/RAM. | Bound connections, reconnect with backoff, heartbeat, handle shutdown/redeploy and shared subscriptions. |
| Scheduled task | PostgreSQL pg_cron for supported SQL work; otherwise a worker/app scheduler. | Use UTC consciously; ensure only one execution where required. |

## Application communication and outbound network

The platform documents managed databases on public DNS/ports with TLS and explicitly says there is no private network for them; a private app-to-app network is not documented. Use the verified website/domain edge for supported HTTP communication, or a managed database/Blob/API for shared data. Protect public endpoints with application authentication and rate controls. Do not rely on undocumented internal DNS, sidecars, or direct container addresses.

Apps use outbound connections from their containers. Current docs warn that external Atlas allowlists may fail because an app's outbound IPv4 is dynamic across restarts; do not assume static egress IP.

GET /v2/apps/{appId}/network/outbound (CLI: squarecloud app network outbound) summarizes the previous 15 minutes. It works for bots as well as websites. It may return at most 64 hosts plus an other bucket, approximate counts, observed protocol/source, and request/byte fields for Square Shield watched destinations; bytes can be null elsewhere. It is telemetry, not a packet capture or complete firewall log. The API may return 409 OUTBOUND_UNAVAILABLE when capture is unavailable and limits calls per app.

## Edge analytics

For websites, use the documented API families:
- analytics for request/visitor/bytes and breakdowns;
- errors for status/path/method counts (5xx by default; request 4xx too);
- performance for edge/origin latency percentiles and slow paths;
- logs for sampled/per-request edge details on eligible plans;
- DNS and domains for configuration/readiness.

Feature availability, retention, and range limits are plan-specific and volatile. Confirm them from the current route schema and account plan.

## Sources

- [Website and API hosting](https://docs.squarecloud.app/en/services/sites.md)
- [Load balancer](https://docs.squarecloud.app/en/services/load-balancer.md)
- [Outbound API](https://docs.squarecloud.app/en/api-reference/endpoint/apps/network/outbound.md)
- [Domains and DNS CLI](https://docs.squarecloud.app/en/cli-reference/domains.md)
- [Network API routes](https://docs.squarecloud.app/en/api-reference/endpoint/apps/network/analytics.md)

