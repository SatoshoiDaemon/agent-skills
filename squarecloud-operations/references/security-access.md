# Security and access management

## API keys and scopes

Authenticate REST calls with an API key in the Authorization header (Bearer prefix optional). Create keys in account security settings. The current docs allow up to 10 named account keys; the secret is shown once. A key with full access includes future scopes. Existing key scopes cannot be edited: create a replacement with the minimum scopes, migrate consumers, verify, then revoke the old key.

Current scopes separate account, application read/control/write/deploy, files, environment variables, snapshots, databases, database credentials, workspace management, AI, MCP, and Blob operations. Review the live authentication page for each route's exact required scope. Resource restriction can limit a key to up to 30 applications/databases. Restricted keys cannot carry Blob scopes because Blob objects belong to the account. Use separate keys for app automation and Blob access.

Scope names can understate impact:
- apps:deploy or files:write can deploy arbitrary code.
- envs:read exposes application secrets.
- snapshots:read can download application snapshots; current auth documentation warns snapshots contain environment variables, while the app snapshot guide describes a ZIP of files. Treat every archive as secret-bearing until this conflict is resolved.
- databases:credentials exposes/resets credentials and certificates.
- workspaces:manage can grant access to other accounts and some shared access can outlive key revocation.

Do not print, paste, commit, or include API keys, passwords, database URIs, PEM private keys, OAuth codes, signed snapshot URLs, or upload tokens in logs, examples, issue reports, or source control. Redact by default.

## OAuth and interactive connections

Square Cloud OAuth is documented for selected MCP clients (currently Claude, ChatGPT, and Claude Code according to the connect guide), not as a general OAuth grant for arbitrary REST callers. Authorizing an MCP client creates a client-named API key with a 90-day lifetime and MCP-specific access. Other MCP clients can use an API key with the mcp scope. Do not assume every OAuth client or agent runtime is supported; use the current MCP connect matrix.

Treat OAuth-issued MCP keys as credentials. Revoke the corresponding key in Square Cloud account security to invalidate it; removing the MCP connection from a client alone does not revoke it. Do not store a user's OAuth token in an application or CI pipeline.

## MCP permissions and action risk

An MCP connection needs mcp scope. Other key scopes determine which tools appear. A read-only configuration uses mcp plus only required read scopes. Tool calls execute when called; MCP is an operations interface, not a separate approval gate. Discover tools and current scope requirements at runtime. Review destructive-operation metadata and independently verify targets.

Current MCP docs report safety snapshots before certain destructive delete/restore actions, but the snapshot may be absent when quota is exhausted or snapshot generation fails. Inspect the returned safety_snapshot result. Never assume a safety snapshot exists.

## Workspace roles and temporary access

Current wire roles are owner, admin, maintain, manager, and view. Dashboard wording maps Development to maintain and Viewer to view. The Dec 5, 2026 role matrix supplied by the user states:

| Role | Database capability |
| --- | --- |
| Viewer / view | Status, metrics, insights |
| Manager / manager | Lifecycle operations |
| Development / maintain | Credentials, Database Explorer, snapshot creation |
| Admin / admin | Password reset, snapshot restore |
| Owner | Create, delete, rename, RAM changes, plus owner authority |

The role matrix and endpoint-specific permissions can differ by resource/action. A separate current Database Explorer page says only the database owner can use Explorer, conflicting with the workspace Development/maintain matrix. Until Square Cloud clarifies this, do not plan a delegated Explorer workflow without checking the dashboard/API result.

Workspace invites and roles are powerful. Current contract supports member access deadlines, per-member alert preferences, activity history, and sharing apps/databases. Grant the lowest role, limit expiry to the required window, and review member/activity history after changes. Date-only expiration is UTC in the current schema; confirm the supported maximum before setting it.

## Secret handling and rotation

Use environment variables/secret stores for app secrets. The current CLI supports multiple account profiles and OS credential storage; verify the installed CLI and use that feature rather than sharing a plaintext token file. CI credentials belong in the CI secret store. New secrets should use CLI --from-file where multiline values or shell parsing matter. Environment-variable file parsing and value quoting are version-sensitive; check current CLI help. Avoid copying PEM certificates into deployment artifacts. The PostgreSQL/MongoDB combined PEM contains a client private key.

Rotate a credential after exposure or operator changes:
1. Identify consumers and current connection pools without printing secret values.
2. Create or reset the credential in a supported interface and securely capture the replacement.
3. Update consumers through secret storage/environment settings.
4. Restart/recycle where required and prove a fresh connection.
5. Revoke the old credential/key and remove old local copies.
6. Check logs and access history for unexpected use.

Password reset behavior differs: PostgreSQL/MySQL/MongoDB new passwords apply to new connections while existing connections may remain; Redis reset restarts it. Certificate rotation restarts the database and invalidates the old certificate. See engine references.

## Runtime and dependency security

Provider-managed runtime security releases can cause short restarts while application files, env settings, DB data, and connection strings are preserved according to the dated announcement. Runtime patch versions are volatile; check current runtime docs. Provider runtime patching does not update the application's dependencies. Keep lockfiles, update dependencies, review security advisories, and rebuild/test your artifact.

The provider announced Cubic vulnerability checks against installed dependencies in December 2026; the exact coverage and enforcement were not independently verified. Treat it as an additional signal, not a replacement for application dependency scanning, lockfile review, or patching.

## Sources

- [API authentication, scopes, and resource restrictions](https://docs.squarecloud.app/en/api-reference/authentication.md)
- [MCP connection methods](https://docs.squarecloud.app/en/mcp/connect.md)
- [MCP permissions and safety](https://docs.squarecloud.app/en/mcp/permissions-and-safety.md)
- [Workspace role contract](https://docs.squarecloud.app/en/api-reference/endpoint/workspace/members/invite.md)
- [Database Explorer](https://docs.squarecloud.app/en/services/databases/explorer.md)
- [Environment variables](https://docs.squarecloud.app/en/platform/environment-variables.md)
- [Runtime introduction](https://docs.squarecloud.app/en/runtimes/introduction.md)
