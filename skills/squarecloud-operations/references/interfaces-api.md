# Operational interfaces and REST API

## Discover tools and versions

Inspect the environment before acting:

- MCP: inspect the active client's registered Square Cloud tools, scopes, and descriptions. Current docs name https://mcp.squarecloud.app/mcp and list 50 tools; the list changes. MCP uses Streamable HTTP. It exposes tools, not resources/prompts, and not every REST/API operation.
- CLI: run squarecloud --version, squarecloud --help, and relevant squarecloud area --help. Current CLI 3.4.1 (released 2026-12-13) is the retrieval baseline. --json is command-specific; status, log snapshots, metrics, outbound inspection, and many resource commands support it. app realtime and commit do not. --raw or rawData may be needed for numeric values.
- REST: fetch https://api.squarecloud.app/v2/openapi.json with GET, inspect info.version, paths, security, schemas, scopes, and error responses. Direct no-cache retrieval on 2026-12-13 returned OpenAPI 3.1.0 version 14.92.0, 55 paths, 76 operation IDs. Latest SDK release source embeds spec 14.82.8; public path/method surface matches, but direct live contract is newer.
- SDKs at retrieval: JavaScript @squarecloud/api 6.2.0, Python squarecloud-api 5.2.0, Go module /v4 4.1.0, Blob @squarecloud/blob 4.3.0, and types @squarecloud/api-types 5.2.0. Verify package registry and module docs before assuming a version.
- CI: official GitHub Action release 2.2.2; check inputs and tag before reuse.
- Dashboard: use for account/billing/key settings, activity history, database Explorer, certificates/download links, and features absent from MCP.

When one interface lacks a capability, fall back to another official interface. Do not build a redundant wrapper if the official CLI, SDK, or API already performs the operation.

## REST request shape

Main API base is https://api.squarecloud.app/v2. API key auth is sent directly in Authorization; some API docs also accept a dashboard session JWT, but automation should use a scoped API key. Do not log the header.

~~~bash
curl --fail-with-body --silent --show-error \
  -H "Authorization: $SQUARECLOUD_API_KEY" \
  -H "Accept: application/json" \
  "https://api.squarecloud.app/v2/apps/<appID>/status?rawData=true"
~~~

Successful responses generally use {"status":"success","response":...}. Failures use {"status":"error","code":"...","message":"..."}. Branch on the stable machine-readable code and HTTP status; never parse message. Use GET /v2/service/status for platform status without an API key.

The full path/method, auth scope, parameters, request schema, success responses, and error statuses per operation are in [api-operations.md](api-operations.md), generated from the current provider OpenAPI document. Blob is a separate v1 API and is documented in [Blob Storage](blob-storage.md).

## Retry and asynchronous semantics

| Result | Operational handling |
| --- | --- |
| 2xx success | Confirm state with a read; a successful request may still need app health verification. |
| 202 SNAPSHOT_PROCESSING | Snapshot generation continues. Poll its list endpoint, not the create POST. |
| 202 SNAPSHOT_RESTORE_PROCESSING | Restore continues asynchronously. Poll the resource's restore-state GET; never re-POST just because the response exceeded its soft deadline. |
| 409 RESTORE_IN_PROGRESS, UPGRADE_IN_PROGRESS, or action conflict | Inspect operation state and wait for conflicting operation. |
| 429 RATE_LIMITED / KEEP_CALM | Respect Retry-After if present; otherwise use endpoint cooldown. Stop tight loops. |
| 503 ACTION_FAILED | A start/stop/restart may have run even though a timely response was not received. Read status before repeating. |
| Other 4xx | Correct input, scope, resource, role, or plan; do not retry unchanged. |
| 5xx | Read service status, then retry a read or idempotent operation a bounded number of times with backoff. For mutations, inspect state first. |

The API uses 409 RESTORE_IN_PROGRESS in current contracts; older source/release notes used 403. Handle by code and current HTTP status rather than an old message.

## High-value API route families

Use [the generated inventory](api-operations.md) for all individual paths. Common operational families include:

- App inventory/status: GET /v2/users/me, GET /v2/apps/status, GET /v2/apps/{appId}, GET /v2/apps/{appId}/status.
- Logs/metrics: GET /v2/apps/{appId}/logs, /metrics, /realtime (SSE).
- Deploys: POST /v2/apps, POST /v2/apps/{appId}/commit, POST /v2/apps/{appId}/restart; commit and restart are distinct.
- App environment: GET, POST, PUT, DELETE /v2/apps/{appId}/envs; POST merges and PUT overwrites all.
- Edge/network: GET /v2/apps/{appId}/network/{analytics,errors,logs,performance,outbound,dns}, POST /v2/apps/{appId}/network/custom, POST /v2/apps/{appId}/network/purge_cache. Check required plan and time range in contract.
- App snapshots: list/create/restore/state at /v2/apps/{appId}/snapshots...
- Database lifecycle/metrics/credentials/snapshots at /v2/databases...
- Workspace membership and sharing at /v2/workspaces...
- AI Gateway: /v2/ai/chat/completions and /v2/ai/decisions.
- Platform status and schema: GET /v2/service/status, GET /v2/openapi.json.

## SDK operation coverage

Official JavaScript, Python, and Go SDKs cover 74 public client operations. Their conformance tests explicitly exclude GET /v2/openapi.json (contract discovery) and POST /v2/git/webhook/{webhook} (provider callback receiver), resolving the 76-versus-74 count. The API spec remains the authority for current request/response schemas. SDK retries are method/error-specific; inspect current SDK docs rather than wrapping all calls in generic retries.

## MCP boundaries and safety

MCP is useful for interactive read/operate tasks, but it is not a universal API. Current docs say it includes the get_outbound_connections tool for any app and omits Blob, AI Gateway, account activity, billing, API-key management, certificate/snapshot downloads, and some account settings. It lists only tools allowed by key scopes. Current docs say tool calls act immediately; destructive operations may take safety snapshots, but the snapshot can be none when unavailable or quota-limited. Read the tool description and permissions-and-safety docs before mutation. For projects above its 1 MB ZIP limit, use CLI, dashboard, Git integration, or REST.

## Rate limits and machine-readable output

API request quotas vary with plan. Current documentation lists per-plan request budgets from 30 to 12,800 requests per 60 seconds and warns sustained excess can block for up to 30 minutes. Endpoint-specific limits are separate. Treat the table as a snapshot and read current [API limitations](https://docs.squarecloud.app/en/api-reference/limitations-and-restrictions.md) before large jobs.

The CLI provides JSON only on commands that advertise it. Prefer raw numbers for comparisons, preserve units, and never parse human status strings when a JSON field exists.

## Sources

- [API introduction](https://docs.squarecloud.app/en/api-reference/introduction.md)
- [Authentication and scopes](https://docs.squarecloud.app/en/api-reference/authentication.md)
- [Errors](https://docs.squarecloud.app/en/api-reference/errors.md)
- [Limits](https://docs.squarecloud.app/en/api-reference/limitations-and-restrictions.md)
- [MCP overview](https://docs.squarecloud.app/en/mcp/overview.md)
- [MCP tools](https://docs.squarecloud.app/en/mcp/tools.md)
- [MCP safety](https://docs.squarecloud.app/en/mcp/permissions-and-safety.md)
- [CLI global flags and CI](https://docs.squarecloud.app/en/cli-reference/global-flags-and-ci.md)
- [SDK introduction](https://docs.squarecloud.app/en/sdks/introduction.md)

