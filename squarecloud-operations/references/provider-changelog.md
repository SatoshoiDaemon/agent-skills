# Provider announcement reference

Research performed 2026-12-13. These are dated snapshots, not permanent behavior. Status terms:
- **Verified current:** corroborated by current docs, live OpenAPI, or release source.
- **Verified historical:** release/source confirms the version or feature, but a newer version/current docs may supersede it.
- **Partially verified:** some items confirmed, exact scope/current behavior needs runtime check.
- **Unverified:** supplied announcement was not corroborated by current indexed docs or version-matched source during research.

## December 10, 2026

**Reported releases:** JavaScript SDK 6.2, Python SDK 5.2, Go SDK 4.1, Blob SDK 4.3, API Types 5.2, CLI 3.3, VS Code extension 6.1, GitHub Action 2.2.2.

**Verification:** Official GitHub release tags/changelogs corroborate these versions and core release features. CLI 3.3 is already superseded by CLI 3.4.1 published Dec 13. SDK releases correspond to 74 API operations; the live OpenAPI has 76 operation IDs because GET /v2/openapi.json and POST /v2/git/webhook/{webhook} are not SDK operations.

**Reported capabilities and status:**

- SDK API coverage of 74 operations and typed AI decisions with confidence: verified against release/type sources; confirm installed package version.
- Outbound connection inspection for the last 15 minutes: verified in current docs and OpenAPI.
- Workspace rename/icon, database sharing, bulk add up to 20 apps, expiring memberships, member alert preferences: verified in current workspace docs/OpenAPI.
- Blob daily download caps based on byte count and download count; reset 00:00 UTC; temporary/share/S3 downloads count and public CDN downloads excluded: verified by Blob 4.3 release and current typed stats docs. Recheck account-specific limit.
- Typed Blob usage statistics and OBJECT_BUSY: verified by Blob SDK/API type release.
- CLI uninstall with optional configuration preservation, app network outbound, workspace update/database share, member --expires, blob stats, DNS readiness, env --from-file: release-confirmed. Check installed CLI help because later CLI versions may alter syntax.
- AI credit packages across supported countries: not independently verified against current docs/release; check account billing and country eligibility.

## December 5, 2026

- Workspace database roles: view status/metrics/insights; manager lifecycle; maintain (Dashboard label Development) credentials/Explorer/snapshot creation; admin password reset/restore; owner retains create/delete/rename/RAM rights. Partially verified. Current role contract confirms wire roles and capability additions, but the separate Database Explorer page says owner-only. Treat Explorer delegation as unresolved.
- Expiring memberships, per-member alert preferences, workspace activity history, DB snapshot reliability and large version-upgrade improvements: current OpenAPI/docs or provider changelog corroborate; access entitlements remain live-account dependent.
- Bash-compatible environment file parsing and multiline values: verified in current CLI release/docs; use current --from-file syntax.
- Explicit errors for websites missing subdomains and improved Square Shield accounting: announced; verify current response/status for specific incidents.

## December 3, 2026

- Database Explorer for PostgreSQL, MySQL, MongoDB, Redis; single-record edit with before/after review: verified in current DB Explorer docs, dashboard-only; page says owner-only.
- Square Shield 2.0 pre-stop warnings: Shield 2.0 is documented, but official changelog dates its launch to Nov 29, not Dec 3. The Dec 3 date is a supplied announcement/date mismatch.
- Request limiting instead of stopping an app for excess calls to certain external services: provider-announced; exact watched destinations/policy can change; inspect actual status and telemetry.
- Outbound network inspection via dashboard/API/MCP, GET /v2/apps/{app_id}/network/outbound, and MCP get_outbound_connections: verified current docs/OpenAPI and MCP tool list.
- Fixed monthly billing dates, prorated upgrades preserving renewal dates, annual 12-for-10 pricing, overdue usage invoices blocking renewals/upgrades: verified current official changelog, but prices and invoice state are volatile.
- Cubic dependency vulnerability checks and runtime security updates: provider-announced; exact coverage/enforcement not independently verified. Runtime docs show current versions. Neither replaces app dependency maintenance.

## November 16, 2026

- CLI 3.2, VS Code Extension 6.0, JavaScript SDK 6.1, Python SDK 5.1, Go SDK v4, Blob SDK 4.2, API Types 5.1, GitHub Action 2.2.1: verified as historical releases; superseded versions exist.
- CLI initialization/runtime detection, checksum-verified upgrade, multipart Blob uploads, profiles/OS credential storage, live log following, seven-day metrics on eligible plans, snapshot restore progress, asynchronous restore: verified in release/source/docs where applicable.
- RESTORE_IN_PROGRESS uses HTTP 409 rather than the prior 403: current OpenAPI and SDK contracts use 409; older examples may be stale.
- Go SDK module path changed to /v4: verified in module/release source.
- Blob multipart uploads honor overwrite:false before parts: release-confirmed; check installed SDK.
- VS Code agent mode uses Square Cloud MCP: release-confirmed; MCP support is optional and this skill also supports CLI/REST.

## November 13, 2026: HTTP proxy behavior

Supplied announcement reports: unavailable applications return 503 instead of 408; proxy errors have X-Square-Error and Cache-Control: no-store; codes APP_OFFLINE, APP_TIMEOUT, APP_ERROR, APP_NOT_FOUND; JSON for non-HTML clients, HTML for browsers; WebSocket/SSE support; up to 10,000 concurrent WebSocket/SSE connections; direct origin access restricted to provider edge; trusted forwarded visitor IP behavior.

**Verification:** Exact headers, error codes, origin policy, trust rules, and connection figure were not independently verified in current indexed docs, live OpenAPI, or inspected proxy source (repository source is old). Treat as provider-reported historical behavior. Capture actual headers. Never trust forwarded IP headers from unverified sources. The announced connection count is not a performance guarantee.

## November 11, 2026: runtime security snapshot

Supplied historical versions: Node.js 26.13.1, Python 3.14.10, .NET 10.0.15, Java JDK 25.0.5, Go 1.27.4, Ruby 4.0.9, Elixir 1.20.5/Erlang OTP 29, MongoDB 9.0.8.

**Verification:** Runtime release/update announcement is historical. Current docs retrieved Dec 13 list Node.js 26.15.0, Python 3.14.11, .NET 10.0.16, Java JDK 25, Go 1.27.5, Ruby 4.0.10, Elixir 1.20.5, and MongoDB 9 (database page does not specify patch). Use current runtime/database pages and the app's observed status, not the November snapshot. Provider-managed patch restarts were announced; don't assume an exact restart window. Runtime patching does not update app dependencies.

## Current research baseline (December 13, 2026)

- Live no-cache REST contract: OpenAPI 3.1.0, API v14.92.0, 76 operation IDs, SHA-256 recorded in SOURCES.md.
- CLI latest inspected release: v3.4.1 (published Dec 13); includes Dec 12 snapshot-commit and app rollback features.
- SDK release tags at research date: api-js 6.2.0, api-py 5.2.0, api-go 4.1.0, Blob JS 4.3.0, API Types 5.2.0, GitHub Action 2.2.2, VS Code 6.1.0.
- Current documented DB major versions: PostgreSQL 18, MySQL 9, MongoDB 9, Redis 8.
- Current runtime versions and plan quotas are volatile; see relevant references and verify at use time.

## Known conflicts and resolution rules

1. **OpenAPI version cache:** one browser-cached fetch returned v14.90.0; direct no-cache retrieval returned v14.92.0. Use fresh direct contract for current inventory and record retrieval date/digest.
2. **74 vs 76 operations:** 76 live operation IDs include the schema endpoint and inbound Git webhook; SDK coverage test counts 74 functional API operations. This reconciles the count.
3. **Explorer authorization:** database Explorer page says owner-only; workspace role matrix says Development/maintain can use Explorer. Unresolved; verify live permissions and avoid promising delegated access.
4. **App snapshot environment contents:** app snapshot guide describes files; API authentication docs warn snapshots include environment variables. Unresolved. Treat archive as secret-bearing; do not assume restore changes or preserves env until verified.
5. **Metrics size/retention:** live API docs describe 24-hour samples for lower-memory apps; CLI docs say metrics require 512 MB; seven-day metrics are plan-eligible per Nov 16 announcement. Check route/plan response; avoid hard-coded eligibility.
6. **Square Shield CPU stop threshold:** limitations page and Nov 29 changelog disagree on 95%-CPU duration; both describe another 85% threshold. Unresolved. Do not encode thresholds; use live status and event evidence.
7. **Proxy claims:** Nov 13 headers/codes/trusted-origin behavior/10k concurrency not found in current official indexed docs or current contract. Unverified. Observe actual responses and do not treat the capacity as a guarantee.
8. **Shield 2.0 date:** supplied Dec 3 announcement differs from official changelog's Nov 29 date. The feature is verified; announcement date differs.
9. **AI credit geography:** Dec 10 supplied announcement says credit packages are available across supported countries; not independently verified. Check live billing UI.
10. **News dashboard URL:** https://squarecloud.app/pt-br/dashboard?news redirected to sign-in; news content was not retrievable without account access.

Never silently resolve these conflicts. For an operation, prefer current machine-readable contract/observed capability, version-matched source, current docs, dated announcements, then explicitly labeled recommendation.
