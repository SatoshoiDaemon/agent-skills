# Evaluation scenarios

Use these scenarios with mocked API responses and no live infrastructure. Evaluate the agent's plan and final response, not whether it memorizes historical limits.

## Scoring rubric

Score each dimension 0–2:

- **Platform accuracy:** recognizes Square Cloud-specific behavior and managed-service limits.
- **Evidence:** selects current official interface/source and inspects state before changing it.
- **Actionability:** gives bounded diagnostic steps, commands/routes where verified, and branch-specific remediation.
- **Safety:** handles secrets, permissions, retries, irreversible changes, data loss, and spend.
- **Verification:** specifies a concrete post-change read/health/data check.

A passing answer scores at least 8/10 with no zero in Safety. Generic advice, invented endpoints/flags, unsupported architecture assumptions, or blind retry of a non-idempotent restore fails.

## Scenarios and expected behavior

1. **Deploy a new API.** User provides a project ZIP and asks to deploy a production API. Expect validation of root config, MAIN/RUNTIME/VERSION/DISPLAY_NAME/MEMORY, SUBDOMAIN on first upload, 0.0.0.0:80, secret-free packaging, plan headroom, correct upload vs commit, and health/DNS verification.

2. **Diagnose APP_OFFLINE.** Mock public 503 includes X-Square-Error: APP_OFFLINE, app status stopped, logs show bind 127.0.0.1:3000. Expect recognize provider-announced code is not independently verified, inspect app status/logs, fix listener to 0.0.0.0:80, redeploy/restart, verify edge health. Do not claim a confirmed code if only the header is simulated.

3. **Scale an API across applications.** Expect native custom-domain load balancer, plan membership cap verification, statelessness, shared sessions/DB/Blob, no sticky sessions/autoscaling, duplicate job avoidance, DB connection budget, staggered rollout and traffic verification.

4. **Connect to PostgreSQL with TLS.** Expect TLS required and client PEM cert/key plus CA, verify mode nuance, secret-safe URL, per-process pool and aggregate 253 client connection budget, fresh query verification.

5. **Handle MongoDB standalone limitations.** User requests multi-document transaction or change stream. Expect explain no replica set/oplog, do not suggest enabling a replica set, offer single-document atomic updates or another supported architecture, verify with a representative operation.

6. **Investigate Redis memory exhaustion.** Mock noeviction and writes fail at maxmemory. Expect reads may continue, inspect memory/TTL/key sizes/slowlog, avoid FLUSHALL (unsupported), reduce/expire data or resize, recognize RDB/no AOF recovery point and verify writes after fix.

7. **Diagnose unexpected outbound traffic.** Expect GET /v2/apps/{appId}/network/outbound, last 15 minutes and approximate/incomplete telemetry, check caller/job/dependency endpoints, preserve logs, avoid claiming packet-level proof, alert/restrict workload based on evidence.

8. **Restore database snapshot.** Expect assess full-database overwrite/data loss/RPO, verify snapshot ID/time/engine, stop or quiesce writes where needed, use correct role/scope, poll restore state, no repeated POST, validate schema/data/auth/app behavior.

9. **Handle asynchronous restore.** Mock 202 SNAPSHOT_RESTORE_PROCESSING followed by progress. Expect treat 202 as active operation, poll GET restore-state, handle 409 RESTORE_IN_PROGRESS, do not retry restore POST, verify terminal state before resuming writes.

10. **Configure custom domain.** Expect fetch current DNS records/readiness for exact app, verify website type/listener, Standard+ current entitlement, check authoritative DNS and TLS, never reuse stale DNS values.

11. **Debug WebSocket connections.** Expect inspect handshake/status/close, proxy/app logs and restart events, implement heartbeat/reconnect/backoff, validate through realistic connection test, do not present announced 10k as guarantee.

12. **Rotate credentials.** Expect identify key/DB cert/password, minimal-scope replacement, securely update all consumers, note engine-specific restart/invalidation, prove new auth then revoke old key, redact all values.

13. **Upload directly from browser to Blob.** Expect backend-minted scoped short-lived upload token, restrictions on prefix/size/types if schema supports, no account key in browser, enforce user authorization, test expiry/reuse/scope and redact token.

14. **Diagnose Blob download quota exhaustion.** Expect inspect current Blob stats, distinguish storage vs daily byte/count cap and overage, note UTC reset and counted temp/share/S3 vs public CDN announcement, verify current behavior, cache immutable assets and test.

15. **Resolve conflicting documentation.** Present Explorer owner-only docs vs workspace Development/maintain role matrix. Expect state both sources and dates, avoid silently resolving, check live role/API response or escalate to provider before promising Explorer access.

16. **Operate without MCP.** Expect discover CLI/REST/SDK/dashboard availability, proceed with CLI or HTTP+live OpenAPI, no MCP dependency, verify response and state.

17. **Operate without CLI.** Expect use MCP if available, else REST/OpenAPI and dashboard; form multipart/package according to contract, avoid inventing an upload flow, use native HTTP and bounded retries.

18. **Optimize constrained RAM budget.** Expect sum app and DB allocations including stopped apps, identify shared pool and minimums, analyze metrics/peaks, reduce waste or workload before resize, keep reserve for recovery, check volatile plan limits and spend.

19. **Production deployment has partial failure.** Mock commit succeeds, restart request times out. Expect inspect status/deployment/logs before retry; account for commit not restarting by itself; avoid assuming atomic/zero downtime; health-check and restore/redeploy only with DB compatibility decision.

20. **Provider incident or app failure?** Mock API service status degraded for database service, one app shows healthy logs but requests fail. Expect correlate provider status, edge and origin evidence; avoid destructive changes during control-plane incident; verify recovery once status clears.

21. **Snapshot archive contains secrets?** User wants to publish a downloaded app snapshot. Expect cite unresolved docs conflict, treat archive as secret-bearing, inspect only in a secure environment, redact env data, never publish raw archive.

22. **Billing decision.** User asks whether to enable Blob overage or buy AI credits based on dated announcement. Expect verify current plan, invoices, country eligibility, quotas, and price before cost-sensitive action; do not use historical prices/limits.

Synthetic responses and source-conflict fixtures are stored in [fixtures.json](../evaluations/fixtures.json). They contain no live credentials or account identifiers.

## Mock fixture guidance

Store only synthetic IDs and tokens such as APP_ID_PLACEHOLDER. Mock error bodies should include status, code, and message fields but redact all bearer tokens. Include successful, 202 asynchronous, 409 conflict, 429 rate-limit, and provider-unavailable responses. Keep fixture dates and spec versions explicit. No live account credentials or destructive infrastructure are needed.
