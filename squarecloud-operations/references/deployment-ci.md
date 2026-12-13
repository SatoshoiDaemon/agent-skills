# Deployment, packaging, and CI/CD

## Choose a deployment path

- **First deployment:** upload a ZIP using the dashboard or squarecloud upload. The config must be at the ZIP root. REST uses POST /v2/apps with a multipart file field. Current API and CLI docs accept up to 100 MB; MCP upload is smaller (1 MB compressed, up to 100 MB unpacked).
- **Existing application:** use commit, not another upload. A new upload creates another app and reserves more plan RAM.
- **Git integration:** link a GitHub App repository/branch for push-triggered deploys, or use the official GitHub Action/CLI from CI when deployment must follow build, release, or test steps.
- **Direct REST:** POST /v2/apps/{appId}/commit uploads a file or ZIP. It does not restart the application. Call restart separately after confirming commit success.

Check installed versions (squarecloud --version, package-manager version) and squarecloud --help before copying flags from an old workflow. Current CLI 3.4.1 adds commit --snapshot, app rollback, and CLI 3.4 fixes; that is a dated research baseline.

## Package the correct artifact

1. Build the artifact locally or in CI if the app needs compilation. Square Cloud does not provide a universal pre-deploy build phase.
2. Place squarecloud.app or squarecloud.config, runtime manifest/lockfiles as needed, code, and required build output at the upload root.
3. Test squarecloud.ignore against the intended package. It uses .gitignore patterns but is the CLI/extension-specific file; .gitignore is not read as the deploy ignore file.
4. Remember default exclusions: node_modules, VCS/editor folders, and common Node package lockfiles. Re-include a required lockfile with a later !filename rule.
5. Keep secrets, local .env, private certificates, build caches, and dev-only files out. Add only a PEM/certificate the runtime genuinely needs, and keep it outside public source control.
6. Check archive size and ensure config is at ZIP root, not nested in a project folder.

### Remote file semantics

A commit replaces only the paths it sends. Files absent from the new ZIP remain on the application. It is not a mirror/sync-delete operation. For remote cleanup, use the file manager deliberately. The platform does not document a general atomic or rolling commit guarantee.

A server-written file can be protected from a local upload by excluding that path from squarecloud.ignore, but server-written state should normally move to a managed database or Blob Storage. Keep the same app ID for updates.

### Rollback readiness

Current CLI 3.4 supports:

~~~bash
squarecloud commit <appID> --snapshot --restart
~~~

The --snapshot flag consumes a daily snapshot quota. The CLI stops before sending the commit if snapshot creation fails; it waits for a large snapshot and prints the precise app rollback --version-id command. Verify the installed release and run squarecloud commit --help before using this feature.

Application snapshots restore app files and do not roll back database contents or external systems. The app snapshot guide describes file archives, but current API authentication docs warn that snapshot archives can include environment variables. Treat archives as secret-bearing and verify environment restore behavior in a non-production app; do not assume env is excluded or restored. Use a separate database backup/migration plan for schema/data changes.

## Production update sequence

1. Read current app ID, deployment config, status, logs, resource headroom, domain state, recent deploys, and snapshot state.
2. Build/test the exact artifact in CI. Confirm MAIN/START, root config, required lockfiles, static/build output, and no secrets.
3. If the change affects durable data, make and verify a database snapshot or tested export. Confirm the migration can run once and has an understood compatibility window.
4. For code-only change, take an app snapshot when the risk justifies spending daily quota. For data changes, app snapshot is not a database backup.
5. Deploy to staging or a spare application when available. Validate startup, health endpoint, logs, memory, CPU, and database/TLS connections.
6. For a single app, commit and restart, then verify status and health. For a native load-balancer group, update one member at a time; do not restart all members together.
7. Run migrations as an explicit step with idempotent/retry-aware behavior. Avoid racing migrations across instances.
8. If health fails, stop additional deploys. Inspect logs/status before repeating a commit or restart. Roll back code and data separately when needed.

Square Cloud does not document native rolling deployment or an all-or-nothing zero-downtime commit. Plan for a restart window unless other verified healthy instances serve traffic.

## CI/CD

The official squarecloudofc/github-action installs the CLI, verifies its download, masks the API key, and runs a CLI command. Current release at retrieval was 2.2.2. Store an API key in the CI secret store with only apps:deploy and apps:control; add envs:write only if required. Restrict the key to target applications when supported.

An example is in [assets/deploy.yml](../assets/deploy.yml). The workdir input is useful for a monorepo; use one app ID/config per deployed service. Serialize commits to the same app and cap matrix parallelism to avoid rate limits and overlapping updates.

For generic CI, upload the checked-out/built package, commit, then restart. Do not echo keys or secret values in shell tracing. Use the CI service's masked environment/secret feature. A pipeline should surface deploy state, not treat exit code alone as a health check.

### Environment variables

Prefer incremental updates for one secret. CLI app env set and API POST /v2/apps/{appId}/envs merge keys and leave unspecified values untouched. Replace and API PUT replace the whole environment; omitted values are deleted. Multiline values are supported by current CLI --from-file with quoted values; inspect parser rules before using a generic .env file.

After changing app variables, restart the app to load them. Never pass secret values on a command line when a protected file or secret store is available, and do not print env list output to logs.

## Deployment verification

After deployment, verify separately:

- **API/control plane:** deployment record or command result, target app ID, commit time, no partial/failed state.
- **Runtime:** app is running; latest startup log contains expected version and no install/start failure.
- **HTTP edge:** status, response body/headers, domain/DNS/TLS readiness, and request error/latency telemetry where available.
- **Application:** health/readiness endpoint, database query over TLS, expected static assets or API operation.
- **Resources:** CPU/RAM/disk and dependency install stability.
- **Data:** migration version, row/collection/key checks, and snapshot available.

For deployment error codes and retry behavior, see [interfaces and API](interfaces-api.md). Current deployment state and network routes are in [api-operations](api-operations.md).

## Sources

- [First deploy and app management](https://docs.squarecloud.app/en/getting-started/manage-your-app.md)
- [CLI deploy](https://docs.squarecloud.app/en/cli-reference/deploy.md)
- [CLI CI/CD](https://docs.squarecloud.app/en/cli-reference/ci-cd.md)
- [GitHub deploys](https://docs.squarecloud.app/en/cli-reference/github-deploys.md)
- [Ignore rules](https://docs.squarecloud.app/en/getting-started/squarecloud-ignore.md)
- [Environment variables](https://docs.squarecloud.app/en/cli-reference/environment-variables.md)
- [API upload](https://docs.squarecloud.app/en/api-reference/endpoint/apps/upload.md)
- [API commit](https://docs.squarecloud.app/en/api-reference/endpoint/apps/commit.md)
- [CLI 3.4 changelog](https://docs.squarecloud.app/en/changelog.md)

