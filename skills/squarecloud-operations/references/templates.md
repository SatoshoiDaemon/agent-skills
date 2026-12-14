# Operational templates

Replace every angle-bracket placeholder with a verified value. Do not place credentials, tokens, private keys, signed URLs, or actual customer data in committed templates.

## Application configuration

The config file must be at the archive root. Current docs require MEMORY, VERSION, and DISPLAY_NAME; MAIN is required unless RUNTIME is set. Use squarecloud.app or squarecloud.config. Values are plain KEY=VALUE lines with uppercase keys and no spaces around equals. VERSION accepts recommended or latest, not a pinned runtime version. Check the current config reference before upload.

### Worker or bot

~~~ini
MAIN=<entry-file-relative-to-project-root>
MEMORY=<planned-MB>
VERSION=recommended
DISPLAY_NAME=<short-name>
DESCRIPTION=<purpose>
AUTORESTART=true
~~~

### Website or API

~~~ini
MAIN=<entry-file-relative-to-project-root>
MEMORY=<planned-MB>
VERSION=recommended
DISPLAY_NAME=<short-name>
DESCRIPTION=<purpose>
SUBDOMAIN=<first-upload-subdomain>
AUTORESTART=true
~~~

Website applications must listen on 0.0.0.0:80. SUBDOMAIN selects website type on first upload and cannot be added to an existing bot/worker. Do not commit secrets in the config. The CLI may add ID after upload; treat it as an identifier, not a credential.

## Ignore file

Square Cloud reads squarecloud.ignore; it does not read .gitignore for deployment packaging. Confirm current CLI exclusions and glob behavior. Example:

~~~gitignore
.env
.env.*
*.pem
*.key
*.log
coverage/
tmp/
!package-lock.json
~~~

Only re-include lockfiles if the runtime/build workflow requires them and current CLI defaults exclude them. Never use ignore rules as a substitute for secret scanning.

## GitHub Actions deployment

This template uses the official Square Cloud Action v2.2.2 baseline, a secret for the API key, a variable for the app ID, and concurrency to prevent overlapping commits. Re-check the action release, supported inputs, CLI version and command help before adopting it.

~~~yaml
name: Deploy Square Cloud application

on:
  push:
    branches: [main]
  workflow_dispatch:

concurrency:
  group: squarecloud-production
  cancel-in-progress: false

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7

      - name: Deploy
        uses: squarecloudofc/github-action@v2.2.2
        with:
          token: ${{ secrets.SQUARECLOUD_API_KEY }}
          command: commit ${{ vars.SQUARECLOUD_APP_ID }} --restart
~~~

Create GitHub secret SQUARECLOUD_API_KEY and repository variable SQUARECLOUD_APP_ID before use. Keep action logs free of secrets. Add build/validation steps before deployment only when your project requires them. For a monorepo set workdir to the app folder; ensure each folder contains the right root config and ignore file. If deploying multiple apps, cap parallel uploads according to current rate limits.

## Infrastructure inventory

| Environment | Workspace | Resource type | Resource ID | Display name | Plan / RAM | Runtime / engine version | Region or host | Domain | Dependencies | Last verified UTC | Owner |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| <env> | <workspace> | <app/database/blob> | <id> | <name> | <plan/allocation> | <runtime/engine> | <region/host> | <domain or none> | <DB/Blob/queue> | <UTC time> | <team role> |

Do not put credentials or full connection strings in the inventory. Record secret reference names only.

## Resource budget

| Resource | Current allocation | Usage evidence/window | Plan pool | Required reserve | Proposed change | Restart impact | Spend/limit verified UTC |
| --- | ---: | --- | ---: | ---: | --- | --- | --- |
| <app or database ID> | <MB> | <metric window> | <MB> | <MB> | <change> | <yes/no/details> | <UTC> |

Include stopped applications because they still reserve plan RAM. Sum all apps and databases; keep capacity for recovery and future rollout.

## Change checklist

- Target outcome and application/database IDs verified:
- Current state captured:
- Current docs, live OpenAPI, CLI/SDK versions checked:
- Plan capacity and quotas checked:
- Dependencies and user impact identified:
- Snapshot/export and data-loss decision recorded:
- Secret scope and access checked:
- Operation is authorized and retry semantics understood:
- Result re-read and health probe completed:
- Rollback/recovery owner and evidence recorded:

## Incident report

~~~text
Incident ID:
Start/end UTC:
Reporter / operator:
Affected account workspace and resource IDs:
Customer/user impact:
Detection and health probe:
Provider status / maintenance evidence:
Recent deploy, restart, resize, credential, or DNS changes:
Timeline (UTC, observation, action, result):
Metrics and HTTP status/latency:
Logs (redacted):
Database/Blob/quota evidence:
Confirmed cause:
Hypotheses not yet confirmed:
Remediation and operator:
Recovery point / known data loss:
Verification after recovery:
Follow-up items and owner:
Escalation reference:
~~~

## Deployment record

~~~text
Environment:
Target app ID:
Source commit or artifact digest:
Config and runtime baseline:
Files included / excluded:
Environment changes (names only):
Database migration:
Snapshot/export ID and timestamp:
Operation and CLI/API version:
Start/restart result:
Health endpoint/result:
Logs/edge metrics checked:
Rollback artifact or snapshot:
Operator and UTC timestamp:
~~~

## Rotation record

~~~text
Credential type and scope:
Consumers/resource IDs:
Replacement created UTC:
Secure reference name:
Consumer updates completed:
Fresh authentication verified:
Old credential revoked UTC:
Potential exposure window:
Logs reviewed (redacted):
~~~
