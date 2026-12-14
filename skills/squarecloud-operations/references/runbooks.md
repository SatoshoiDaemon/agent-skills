# Operational runbooks

Use the common evidence sequence first: record UTC time and resource IDs; check provider status; inspect current state; capture narrowly scoped logs/metrics; make one bounded change; re-read state and run a user-level health check. Redact secrets. For every change preserve a recovery path and record the before/after state.

## Initial application deployment

- **Symptoms:** New app/API/site/worker must be provisioned.
- **Evidence:** Runtime/config, project root, framework start command, required env names, desired app type, RAM plan headroom, public DNS requirement.
- **Diagnostic sequence:** Confirm runtime from current supported list; validate squarecloud.app at archive root; ensure MAIN or RUNTIME is correct; review squarecloud.ignore and package; verify whether SUBDOMAIN is needed on first upload.
- **Interfaces / commands:** CLI squarecloud upload --help and squarecloud upload; dashboard first deploy; REST POST /v2/apps with live OpenAPI schema; official GitHub Action for later commits.
- **Decision / remediation:** Website/API requires SUBDOMAIN at first upload and listener 0.0.0.0:80; bots/workers omit SUBDOMAIN. Use app minimum RAM (256 MB worker, 512 MB web at research baseline) within account pool.
- **Verification:** Inspect returned app ID/status, logs, expected route/health endpoint, DNS readiness and TLS. Confirm app has not accidentally been duplicated.
- **Recovery / escalation:** Correct config and commit/restart; if first app type is wrong it cannot be converted, so provision intended type and migrate traffic. Escalate if upload/start fails with a reproducible platform error.

## Production application update

- **Symptoms:** Release needs to reach an existing app.
- **Evidence:** App ID, current deployment/version, changed file list, migration plan, env changes, snapshot/quota, health baseline.
- **Diagnostic sequence:** Confirm commit targets existing app, package excludes secrets, config root matches app, and DB migration is compatible with old and new code.
- **Interfaces / commands:** CLI squarecloud commit APP_ID --restart after checking help; REST POST /v2/apps/{appId}/commit then explicit restart if desired; GitHub Action with serialized deploy concurrency.
- **Decision / remediation:** Stage schema changes before code that requires them. Commits replace submitted paths but leave absent paths; API commit alone does not restart. Uploading instead creates a second app.
- **Verification:** Read deployment/current status, confirm restart and healthy logs, exercise representative requests, check edge errors/latency and DB metrics.
- **Recovery / escalation:** App snapshot/rollback can restore files, but DB migration and env changes are separate. Stop rollout and use a compatible code fix or coordinated DB restore when justified. Escalate if all members in a domain fail.

## Failed deployment

- **Symptoms:** Commit/upload errors, app starts old code, crashes, or health check fails.
- **Evidence:** CLI/API output, deployment history, exact artifact file list, config, recent logs, status, restart events, runtime version.
- **Diagnostic sequence:** Distinguish upload rejection from restart/start failure; compare remote changed paths with artifact; check runtime/config/dependency resolution; inspect platform status and app logs.
- **Interfaces / commands:** CLI deployment history/status/logs; REST GET /v2/apps/{appId}/deployments and /status and /logs; inspect CLI --help and current API schema.
- **Decision / remediation:** If files committed but process not restarted, restart once after confirming intended files. If startup fails, fix config/dependencies or deploy known-good artifact. Do not assume deployment was atomic.
- **Verification:** Confirm running release via a version endpoint/log marker, then run health request and inspect recent logs.
- **Recovery / escalation:** Restore known-good app snapshot or redeploy previous artifact; handle DB migration separately. Escalate with request IDs, UTC window, deployment history, and redacted output.

## Application offline

- **Symptoms:** App status stopped/offline, no response, or health probe fails.
- **Evidence:** GET /v2/apps/{appId}/status, latest logs, last deploy/restart, stop reason, RAM/CPU/disk, platform status.
- **Diagnostic sequence:** Check provider status; determine manual stop, crash, OOM, disk-full, Square Shield, or startup error; check SUBDOMAIN/listener for web apps.
- **Interfaces / commands:** Dashboard/CLI app status and logs; REST GET app status/logs; CLI squarecloud app start APP_ID only after cause is understood.
- **Decision / remediation:** Fix root cause before start if limit-driven. Ensure website binds 0.0.0.0:80. A stopped app still reserves RAM.
- **Verification:** Start/restart if appropriate; confirm running state, recent boot log, and health URL.
- **Recovery / escalation:** Revert a bad release or lower workload. Escalate repeated unexplained stops with timestamps, status reason, resource history, and log excerpt.

## HTTP 503 and proxy errors

- **Symptoms:** Browser/API client receives 503, connection refused, timeout, or proxy-generated error.
- **Evidence:** Exact status, response headers/body, UTC request time, hostname, app status/logs, DNS/TLS readiness, edge performance/error data.
- **Diagnostic sequence:** Determine whether no app maps to host, app is offline, listener address/port is wrong, headers time out, or origin closes invalidly. Compare origin probe/logs with edge result.
- **Interfaces / commands:** curl -i to public URL; GET app status/logs, network DNS/errors/performance/logs routes; provider status.
- **Decision / remediation:** Use evidence such as X-Square-Error if present, but exact announced codes/headers remain unverified. Fix origin binding, boot, TLS/DNS, or slow route. Do not treat proxy HTML/JSON as app payload.
- **Verification:** Repeat same URL and method; confirm status/body and edge metrics improve.
- **Recovery / escalation:** Roll back faulty release or remove broken balancer member. Escalate with response headers and request time if provider edge fails while origin is healthy.

## High memory use and OOM

- **Symptoms:** RAM approaches allocation, app restarts/stops, memory warning or OOM log.
- **Evidence:** RAM samples, app logs, runtime heap/GC, recent workload/deploy, process concurrency and app allocation.
- **Diagnostic sequence:** Separate leak from startup spike/cache growth; profile heap/native buffers; correlate with request rate and job concurrency; verify plan pool.
- **Interfaces / commands:** Dashboard/CLI metrics and logs; REST GET /v2/apps/{appId}/metrics and status; app-level profiler if available.
- **Decision / remediation:** Bound caches, concurrency, uploads, and queued work; stream large data; right-size MEMORY only when account headroom exists. App RAM also influences CPU/bandwidth.
- **Verification:** Observe several samples under representative load; confirm no repeated stop and health remains stable.
- **Recovery / escalation:** Reduce traffic or disable the offending job, then restart after evidence capture. Escalate unexplained OOM with allocation and timeline.

## CPU saturation

- **Symptoms:** High CPU, latency, request throttling or stop.
- **Evidence:** CPU samples, request rate/latency, app logs/profiles, job concurrency, Shield messages.
- **Diagnostic sequence:** Correlate saturation with route, deploy, cron, retries, or external service calls; check DB wait time and outbound throttling.
- **Interfaces / commands:** App metrics, logs, edge performance/errors, outbound network, service status.
- **Decision / remediation:** Profile hot path; cap worker/request concurrency; cache appropriately; add a website replica within current load-balancer limits or raise app RAM if shared budget permits. Do not rely on undocumented CPU thresholds.
- **Verification:** Compare p95/p99 and CPU under equivalent traffic; confirm no new error increase.
- **Recovery / escalation:** Revert recent CPU-heavy code or reduce load. Escalate repeated Shield action with timestamps and utilization evidence.

## Disk exhaustion

- **Symptoms:** App/database writes fail, logs or snapshots fail, database stops.
- **Evidence:** Correct resource disk metric, file/object inventory, DB size, temp/log/profiler usage, last successful snapshot.
- **Diagnostic sequence:** Identify app disk vs fixed database disk vs Blob storage; locate generated files/logs/temp data; check snapshots and growth rate.
- **Interfaces / commands:** Dashboard metrics/files; CLI file list/snapshot; DB metrics and engine diagnostics; Blob stats endpoint/CLI.
- **Decision / remediation:** Remove only verified disposable files; rotate/truncate diagnostic logs where engine permits; move durable user media to Blob; databases have fixed 10 GB disk in current docs.
- **Verification:** Confirm free space and successful write/query/snapshot, then monitor growth.
- **Recovery / escalation:** Restore from a verified export only if corruption occurred. Escalate if disk usage is inconsistent or cannot identify files safely.

## Square Shield intervention

- **Symptoms:** Resource warning, limited external requests, temporary suspension, or stop.
- **Evidence:** Dashboard/email warning, status/stop reason, app logs, RAM/CPU/disk/request patterns, outbound host list.
- **Diagnostic sequence:** Capture exact event time; check platform status; correlate with deploy and load; inspect outbound telemetry, noting it is approximate and may omit hosts/bytes.
- **Interfaces / commands:** App status/logs/metrics, GET outbound connections, Dashboard Shield notice and email.
- **Decision / remediation:** Reduce offending resource/request rate, correct retry storm, resize within budget, or roll back. Threshold announcements conflict; rely on actual current event evidence.
- **Verification:** Confirm warning clears and request/service health returns; monitor new resource samples.
- **Recovery / escalation:** Resume only when the cause is controlled. Escalate with provider warning, event time, resource evidence, and redacted logs.

## Database connection failures

- **Symptoms:** Timeout, refused connection, TLS/auth failure, too many clients.
- **Evidence:** Engine status, exact sanitized error, current host/port, driver version, TLS options, connection counts, app egress/network behavior.
- **Diagnostic sequence:** Check provider status and DB running state; test DNS/port; verify TLS (PG/Mongo require client cert), authSource for MongoDB, current password, driver auth support, and pool size.
- **Interfaces / commands:** Database status/metrics/certificate routes; engine client with secret redacted; CLI/dashboard DB info.
- **Decision / remediation:** Use TLS; refresh cert/credentials if rotated; reuse one pool/client per process; total connections across apps/workers must stay below engine limit (current docs 256, PG 253 clients).
- **Verification:** Run fresh authenticated TLS connection and a harmless query from the app environment.
- **Recovery / escalation:** Recycle pools after secret change. Escalate if direct connectivity fails from multiple networks while DB reports healthy.

## Database performance degradation

- **Symptoms:** Slow queries, rising latency, connection exhaustion, high RAM/disk or slow starts.
- **Evidence:** Engine metrics/Insights, slow query profile, query plans, connection distribution, DB size/free disk, app latency.
- **Diagnostic sequence:** Separate client-pool wait from DB execution; inspect slow statements, explain plan/index use, lock waits where supported, temp files, and recent data growth.
- **Interfaces / commands:** Dashboard Insights/metrics; PostgreSQL pg_stat_statements/EXPLAIN; MySQL EXPLAIN/slow_log; Mongo profiler/explain; Redis SLOWLOG/INFO-supported fields.
- **Decision / remediation:** Add indexes/query bounds, batch imports, cap pools, avoid full scans/large Redis commands, resize only after evidence and plan check. Do not assume server admin access or arbitrary configuration.
- **Verification:** Re-run representative query and compare latency, connections, and disk.
- **Recovery / escalation:** Roll back a bad query/index migration if safe. Escalate provider-side latency with engine metrics and query evidence.

## Database recovery

- **Symptoms:** Corruption, deleted/changed data, failed migration, or DB unavailable after restore.
- **Evidence:** Engine/version, current and target snapshot IDs/time, RPO, write pause feasibility, restore state, app schema version and credentials.
- **Diagnostic sequence:** Verify snapshot exists and matches engine; check current status/restore operation; determine data that will be lost and whether DB-wide restore is acceptable; save external export if possible.
- **Interfaces / commands:** CLI/dashboard DB snapshot list/create/restore; REST DB snapshot list/create/restore-state routes; engine docs.
- **Decision / remediation:** Restore only from verified target and coordinate writes/apps. DB restore replaces entire DB. For migration errors prefer forward fix if restore would erase valid writes.
- **Verification:** Poll asynchronous restore state; verify schema, users, indexes, representative data, TLS/auth, and app transactions.
- **Recovery / escalation:** Update/recycle consumers with restored credentials where needed. Escalate failed restore with snapshot ID, terminal code, and UTC time; never send secrets.

## Credential rotation

- **Symptoms:** Planned rotation, exposed API key/password/certificate, or auth errors.
- **Evidence:** Secret consumers, scope/resource restrictions, key age, DB engine, active pools, dependent app IDs/workspaces.
- **Diagnostic sequence:** Identify exact credential type; create replacement with minimum scopes; check rotation behavior and outage impact; stage new secret securely.
- **Interfaces / commands:** Account security dashboard/API-key UI; DB credential/certificate endpoint; CLI env set --from-file or dashboard environment settings.
- **Decision / remediation:** Update consumers, restart/recycle where required, test new connection, then revoke old credential. Redis password reset restarts; DB cert replacement restarts.
- **Verification:** Prove fresh authenticated request/DB connection and search logs for auth failures without printing values.
- **Recovery / escalation:** Retain old credential briefly only if provider permits and exposure risk is controlled; otherwise prioritize revocation and outage mitigation. Escalate unexpected widespread invalidation.

## Domain and TLS failure

- **Symptoms:** Domain not resolving, readiness incomplete, certificate warning, wrong app served.
- **Evidence:** Current required records, authoritative DNS answers, domain attachment, app type/status, TLS certificate/hostname, edge response.
- **Diagnostic sequence:** Fetch per-app DNS requirements; compare record names/targets and proxy settings; verify TXT validation and CNAME/A records at authoritative and public resolvers; inspect domain mapping.
- **Interfaces / commands:** GET /v2/apps/{appId}/network/dns, dashboard/CLI app network dns, dig/nslookup, curl -Iv.
- **Decision / remediation:** Apply only current per-domain records. Ensure app was created as website and binds 0.0.0.0:80. Wait bounded DNS propagation; do not repeatedly detach/attach.
- **Verification:** Read readiness state, confirm certificate hostname and successful HTTPS response.
- **Recovery / escalation:** Restore prior DNS record set if unrelated domains break. Escalate persistent mismatch with resolver output and current required records.

## WebSocket and SSE failure

- **Symptoms:** Upgrade rejected, stream closes, reconnect loop, missing events.
- **Evidence:** Client handshake/status, proxy headers, app logs, app status, connection count, timeout/heartbeat interval.
- **Diagnostic sequence:** Verify website endpoint and upgrade headers; compare a simple test client; check whether application sends heartbeat and handles reconnect; correlate closure with restart/deploy.
- **Interfaces / commands:** curl for SSE; websocket test client; app logs/status; edge network logs/performance.
- **Decision / remediation:** Implement bounded reconnect with jitter, heartbeat, idempotent replay/cursor, and graceful shutdown. Do not treat the provider-announced connection capacity as guarantee.
- **Verification:** Hold representative connections through a realistic window; verify delivery order and recovery after restart.
- **Recovery / escalation:** Roll back proxy-sensitive config or reduce connection load. Escalate with handshake and close codes if edge behavior fails with a healthy origin.

## Horizontal scaling

- **Symptoms:** API throughput/availability must increase or one instance is saturated.
- **Evidence:** Current plan, domain/load-balancer membership and limits, statelessness, shared sessions/files/jobs, DB connection budget.
- **Diagnostic sequence:** Confirm domain is eligible, app is website, health baseline exists, and each instance has compatible code/env. Inventory job schedulers and per-process pools.
- **Interfaces / commands:** GET /v2/apps/load-balancers, domains API, CLI/dashboard domain configuration, app status/metrics.
- **Decision / remediation:** Add an application and attach same custom domain within current plan cap. Share sessions/data via DB/Blob; use one scheduled worker or distributed lock. Native LB is round-robin, no sticky sessions or autoscaling.
- **Verification:** Probe repeated requests, confirm all members healthy and receiving traffic, inspect edge errors/latency and DB connection count.
- **Recovery / escalation:** Remove an unhealthy member and confirm service. Escalate if healthy members are not routed or membership state differs from API.

## Resource resizing

- **Symptoms:** App or database needs more/less RAM or user wants to reclaim plan capacity.
- **Evidence:** Current allocation, plan pool/free RAM, utilization trend, min/max, restart implications, connected apps/databases.
- **Diagnostic sequence:** Reconcile all allocations including stopped apps; check metrics and workload. Verify current limit/plan entitlement and any in-progress restore.
- **Interfaces / commands:** Dashboard/CLI settings; app config MEMORY on initial creation; database edit API/CLI.
- **Decision / remediation:** Resize only with explicit impact acceptance. App config/main/runtime may not be changeable in place; database engine resize behavior varies. Keep spare RAM for deployment and recovery.
- **Verification:** Re-read allocation/status, confirm restart if required, run health check and sample metrics.
- **Recovery / escalation:** Revert to prior size if instability and pool allows. Escalate failed resize or unexplained lost capacity.

## Blob download quota exhaustion

- **Symptoms:** Downloads fail while objects exist; usage hits a daily byte or count cap.
- **Evidence:** GET https://blob.squarecloud.app/v1/account/stats, CLI blob stats, object visibility/cache path, current UTC reset time, request volume.
- **Diagnostic sequence:** Determine storage quota vs daily download limit vs account overage. Check whether clients use temp/share/S3 links (counted) or public CDN (announced excluded).
- **Interfaces / commands:** Blob stats API/CLI, Blob dashboard, application logs.
- **Decision / remediation:** Reduce duplicate downloads, use public CDN for intended public assets, cache immutable content, and avoid repeated polling. Verify current counters and overage settings.
- **Verification:** Test a small known object on intended access path and confirm usage counter/response.
- **Recovery / escalation:** Wait for the UTC reset or follow current account plan options; do not bypass limits. Escalate if counters disagree with observed downloads.

## Concurrent Blob modification

- **Symptoms:** OBJECT_BUSY, inconsistent replacement/delete or repeated write conflict.
- **Evidence:** Object key, operation timestamps, request IDs, current metadata/content version, concurrent writers.
- **Diagnostic sequence:** Read current object state and identify overlapping upload/delete/restore processes; verify whether prior request completed.
- **Interfaces / commands:** Blob API/SDK stats and object metadata/list operations; current CLI help.
- **Decision / remediation:** Serialize changes to one key; prefer immutable release keys. Bounded exponential backoff with jitter only after confirming operation is retryable.
- **Verification:** Read object back and compare size/hash/content type/cache metadata.
- **Recovery / escalation:** Re-publish from known source to a fresh immutable key. Escalate repeated busy state with request IDs and timeline.

## Snapshot restoration

- **Symptoms:** Restore is accepted but takes time, returns 409, or remains pending.
- **Evidence:** Resource ID, snapshotId/versionId, create time, initial response, restore-state payload, current app/DB state.
- **Diagnostic sequence:** If 202, poll GET restore-state. If 409 RESTORE_IN_PROGRESS, inspect the active restore. If timeout, inspect state before retry. Verify correct snapshot and restore blast radius.
- **Interfaces / commands:** Dashboard snapshot view; CLI app/db snapshot restore --help; REST POST restore and GET restore-state.
- **Decision / remediation:** Do not issue another restore while active. For terminal failure, follow returned code and choose a known-good snapshot. DB restore is whole-database; app restore replaces files.
- **Verification:** Wait for terminal success, inspect resource status, verify app/DB content and representative end-to-end request.
- **Recovery / escalation:** Reapply compatible env/schema state and resume writes carefully. Escalate long-running restore with progress, elapsed UTC time, and redacted response.

## Rollback

- **Symptoms:** Release introduces errors or incompatible behavior.
- **Evidence:** Known-good artifact/snapshot, current DB schema, env diff, edge metrics, queue state and writes after release.
- **Diagnostic sequence:** Establish whether failure is code, env, schema, or provider. Determine if DB migration is backward-compatible and whether rollback loses writes.
- **Interfaces / commands:** Current CLI app rollback/snapshot help; deployment history; app snapshot restore; database snapshot restore only with explicit data-loss decision.
- **Decision / remediation:** Prefer redeploying previous artifact or app file snapshot. Restore DB only when required and after write impact review. Preserve external effects/idempotency state.
- **Verification:** Confirm intended release marker, health, schema compatibility, background job behavior and edge errors.
- **Recovery / escalation:** If old version cannot work with new schema, forward-fix or migrate under controlled plan. Escalate when no verified recovery point exists.

## Platform incident

- **Symptoms:** Multiple resources fail, provider API errors, widespread edge latency, or maintenance notices.
- **Evidence:** GET /v2/service/status, official status/maintenance pages, affected resource IDs/regions, request IDs, time window.
- **Diagnostic sequence:** Check status and dependencies; compare unrelated apps/accounts where available; distinguish API control-plane errors from app/data-plane failures.
- **Interfaces / commands:** API service status; provider status/dashboard; app/DB status and logs; bounded external probes.
- **Decision / remediation:** Avoid destructive changes while provider state is uncertain. Queue safe intent, respect Retry-After, and use bounded retries only for idempotent reads.
- **Verification:** Confirm provider incident cleared and validate each affected application/database separately.
- **Recovery / escalation:** Reconcile any partially completed operations. Escalate with UTC timeline, request IDs, response codes, and impact.

## Cost optimization

- **Symptoms:** Plan usage/overage or AI/Blob/API cost is rising.
- **Evidence:** Current billing period and invoices, allocations including stopped apps, usage breakdown, Blob storage/download stats, AI token usage.
- **Diagnostic sequence:** Verify current pricing and entitlements; find idle allocations, duplicate apps, oversized pools, download loops, overage settings, and AI retries.
- **Interfaces / commands:** Dashboard billing/plans; API usage/stats routes; CLI inventory; app/database metrics.
- **Decision / remediation:** Reduce only after checking service headroom and recovery impact. Delete only confirmed obsolete resources with backup decision. Tune caches, quotas, concurrency and pool sizes. Do not estimate from historical prices.
- **Verification:** Compare next observed usage with the same workload window; confirm availability and no quota errors.
- **Recovery / escalation:** Restore capacity or disable overage changes if service degrades. Escalate unexplained billing deltas with invoices and UTC usage periods.
