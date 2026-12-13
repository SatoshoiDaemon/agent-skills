# Snapshots, disaster recovery, billing, and capacity

## What a snapshot protects

**Application snapshots** are ZIP archives used to recover app files. Restore replaces the app files and starts the app. A commit can replace paths but leaves unsent remote paths; a snapshot restore replaces the file set. The application guide describes snapshots as files, while the current API authentication warning says snapshots contain environment variables. Treat downloads as secret-bearing and verify restore behavior with a non-production app; do not claim env settings are excluded or restored until the provider resolves the doc conflict. App snapshots do not protect a managed database or Blob objects.

**Database snapshots** are engine exports of the whole database instance, not an application rollback. They may restore schemas, users/passwords, roles, certificates, and data according to engine. Redis keeps its current password on restore. Read the engine-specific reference and current service docs before recovery.

Current docs report daily automatic app snapshots on Pro/Enterprise; Hobby/Standard rely on manual snapshots. Managed databases have one automatic daily snapshot. Current retention: newest snapshot per resource kept 30 days and older snapshots 7 days. At the 2026-12-13 research baseline, the documented manual snapshot allowance is (plan RAM in MB / 256) × 2 per 24 hours, shared at the account level; workspace members together use at most half the owner allowance. The daily restore cap is the same allowance, shared across app and database restores and counted separately from snapshot creation. Separate per-user/per-resource cooldowns also apply. A 429 DAILY_SNAPSHOTS_LIMIT_REACHED or DAILY_RESTORES_LIMIT_REACHED will not be fixed by an immediate retry and a refused request may extend the cooldown. These quotas are volatile: inspect current docs/account state before planning a backup cadence or recovery operation.

## Create, list, download, restore

Use dashboard or CLI for guided operation; REST for automation. Use exact snapshotId/name and versionId returned by listing, never synthesize them. Treat signed URLs and downloaded archives as secrets and store external copies in an access-controlled encrypted location if your RPO requires independent retention.

A large snapshot create can return 202 SNAPSHOT_PROCESSING and continue in the background. Both app and database create routes currently document a roughly 90-second synchronous window, then list visibility typically within roughly two minutes. The signed download URL is documented as valid for one hour; download promptly and store the archive securely. Poll the snapshot listing; do not POST again to poll. Current app snapshot URL is short-lived (documented one hour). A restore can also return 202 SNAPSHOT_RESTORE_PROCESSING; poll the restore-state endpoint until terminal success/failure. Some versions expose progress. A 409 RESTORE_IN_PROGRESS is an active restore, not authorization failure; wait and inspect state.

For databases, restore replaces the entire instance state with the snapshot state; it is not a table-level rollback. Current docs state the live DB is swapped only if restore succeeds; failed restore leaves current database untouched. Confirm against the engine's current docs. App restore stops, replaces files, and starts the application. During restore, lifecycle calls can receive 409.

Do not retry a restore POST after 202 or an ambiguous timeout until the restore-state endpoint proves no restore is running. A failed/corrupt snapshot should lead to another known-good snapshot or external export, not repeated blind retry.

## Recovery objectives and validation

Define:
- **RPO**: maximum acceptable lost writes. A daily automatic database snapshot can imply close to a day of data loss; actual snapshot time and workload matter. It does not provide point-in-time recovery.
- **RTO**: maximum acceptable time to restore service, including snapshot export/import, app boot, DNS/client recovery, credential updates, and data validation.
- **Recovery source**: provider snapshot, separately retained export, or both.

Test restores into a safe target when the provider permits. Validate:
1. terminal restore state and service running;
2. expected app version/files or DB schema/roles/indexes/record counts;
3. TLS and fresh authentication;
4. application health and representative read/write paths;
5. no unexpected migration rerun, stale credential, or data-format mismatch;
6. monitoring, DNS/edge health, and downstream integrations.

A code rollback and DB rollback are separate. Reverting app files does not reverse a schema migration; restoring a DB snapshot can erase valid writes after the snapshot. Prefer backward-compatible expand/migrate/contract schema changes and forward-fix when possible. For a coupled rollback, coordinate code version, schema version, background jobs, and write quiescence.

## Deployment rollback

Before a risky deploy, inspect current release, snapshot availability/quota, database migration status, environment changes, and app health. Save the current config/artifact and separately export DB data if the RPO needs it. An app snapshot rollback restores files, not necessarily env/database state. Current CLI releases also expose app rollback/snapshot commands; confirm the installed CLI's help and target syntax.

After rollback, verify the booted release, database compatibility, external API side effects, and live requests. Keep a rollback window and prevent another deploy from racing the restore.

## Plan and shared capacity

Plan RAM is an account pool shared by running and stopped apps and managed databases. Stopped apps keep their allocation reserved. App RAM also influences CPU and bandwidth allocation. App disk is 10 GB; each managed database also has fixed 10 GB. Database RAM changes restart PostgreSQL/MySQL/Redis; current docs say MongoDB keeps running for a RAM change. Confirm plan headroom before allocation.

Custom-domain balancing currently allows Standard 2, Pro 5, Enterprise 10 apps per domain; plan entitlements are volatile. There is no documented autoscaling, database replica/failover, private network, or built-in DB pooler.

## Billing and volatile limits

Prices, resource pools, API rate limits, storage/download quotas, AI allowances, snapshot quotas, and plan features change. Verify the current plan page and account billing before a cost-sensitive decision.

The December 3, 2026 provider announcement reports fixed monthly billing dates, prorated upgrades preserving renewal dates, annual pricing equivalent to twelve months for the price of ten, and outstanding usage invoices blocking renewal/upgrades. Current official changelog corroborates these terms. Do not calculate a quote from this historical snapshot; inspect current checkout/account billing.

Blob may have storage overage billing when enabled, and its daily download cap is distinct from the monthly storage allowance. AI usage may use included token quotas, credit packages, or pay-as-you-go based on country/plan. Verify current controls before enabling overage, buying credits, or scaling workload.

## Sources

- [Application snapshots and restore](https://docs.squarecloud.app/en/getting-started/manage-your-app.md#snapshots)
- [Application snapshot API](https://docs.squarecloud.app/en/api-reference/endpoint/apps/snapshots/create.md)
- [Application restore API](https://docs.squarecloud.app/en/api-reference/endpoint/apps/snapshots/restore.md)
- [Database snapshots and retention](https://docs.squarecloud.app/en/services/databases.md#snapshots-and-restore)
- [Plans and shared RAM](https://docs.squarecloud.app/en/platform/plans.md)
- [Current billing and plan terms](https://docs.squarecloud.app/en/platform/plans.md)
- [Provider changelog](provider-changelog.md)
