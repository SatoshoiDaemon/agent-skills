---
name: squarecloud-operations
description: Operate Square Cloud infrastructure across applications, websites, APIs, databases, Blob Storage, networking, workspaces, AI Gateway, deployments, monitoring, backups, security, and billing. Use when inspecting, provisioning, configuring, deploying, scaling, troubleshooting, restoring, or automating Square Cloud resources through the dashboard, MCP server, CLI, REST API, SDKs, or CI pipelines.
---

# Square Cloud Operations

Use this skill for Square Cloud infrastructure work. Keep Square Cloud's managed-container and managed-service boundaries in view; do not assume VPS, Docker, SSH, private networking, database replication, autoscaling, or deployment guarantees without current evidence.

## Operational workflow

1. Translate the request into a target state and identify whether it changes production, causes a restart, overwrites data, exposes a public endpoint, or changes spend.
2. Discover the available interfaces and their installed versions. Inspect command help or the current OpenAPI contract when syntax or coverage is uncertain.
3. Identify the account, workspace, resource ID, plan, and environment. Resolve ambiguous names with read-only inventory calls.
4. Inspect current status, configuration, logs, metrics, deployment state, and relevant limits. Read only the references needed for this task.
5. Verify volatile behavior against current official docs, the live OpenAPI contract, release tags, and observed interface capabilities. Record conflicts rather than silently picking one.
6. Check dependencies and impact: shared RAM, domains, load balancer members, database clients, scheduled work, secrets, and snapshot quotas.
7. Perform only the operation the user authorized. Take a suitable snapshot before a risky code or data change when available. Do not impose blanket restrictions on commits, pushes, or deployments.
8. Treat timeouts, 202 responses, 409 conflicts, rate limits, and partial failures according to operation semantics. Bound retries; inspect state before repeating a request that may already have succeeded.
9. Verify the resulting state through a second read, health request, logs, metrics, DNS readiness, restore state, or application-level check.
10. Report what changed and the evidence that it worked, including unresolved source conflicts, limitations, and any recovery action still needed.

## Interface selection

- Use the official MCP server for interactive inventory, status, logs, metrics, supported lifecycle operations, and network inspection when its tools and scopes cover the request. Discover tools at runtime; it does not expose every API, Blob, billing, key-management, or account-activity operation.
- Use the CLI for local packaging, upload/commit, log following, snapshots, rollback, environment files, and CI. Check squarecloud --version and the relevant --help; use --json or --raw where that command supports it.
- Use REST for direct, scriptable operations and contract-level coverage. The base is https://api.squarecloud.app/v2; Blob has a separate API at https://blob.squarecloud.app/v1. Read [the live route inventory](references/api-operations.md) and use the live OpenAPI schema for request and response details.
- Use an official SDK for repeated automation or application integration. Verify the installed package and release before relying on a version-specific method.
- Use the official GitHub Action for CI deployments. Use the dashboard for first-party operations that have no suitable programmatic interface, account access, billing, credentials/certificates, Database Explorer, or when access control requires it.
- If MCP or CLI is unavailable, continue with another supported interface. Terminal plus HTTP is sufficient for REST and Blob API operations; do not make this skill depend on an MCP implementation.

## Square Cloud invariants

- An upload creates a new application. A commit updates an existing application; it replaces sent paths but leaves other remote files in place. The API commit does not restart the app.
- Applications are isolated containers with a plan-shared RAM budget and a persistent 10 GB app disk. A restart preserves files and environment variables. Commits and snapshot restores can replace files. Move durable shared state to a managed database or Blob Storage.
- A web application is created as a website by setting SUBDOMAIN on its first upload. Websites listen on port 80 and host 0.0.0.0; the app's type cannot later be converted between website and non-website.
- Managed databases require TLS, use public addresses, and are single instances without a private network, built-in pooler, replicas, or failover. Respect engine-specific permission and feature limits.
- Plans, runtime versions, quotas, role capabilities, API rates, Blob limits, and AI allowances change. Verify them at operation time, especially before spending, resizing, rotating credentials, restoring, or choosing a capacity design.
- Never put real API keys, passwords, connection strings, private keys, signed snapshot URLs, or upload tokens in examples, commits, logs, or reports. Do not print secret values while diagnosing.
- Platform status, proxy errors, application errors, and database errors are distinct evidence. Correlate provider status, edge telemetry, resource status, application logs, and an application-level health check before attributing an incident.

## Reference routing

Read only the detail relevant to the task:

- [Platform, compute, configuration, and runtimes](references/platform-compute.md)
- [Deployment, packaging, and CI/CD](references/deployment-ci.md)
- [Interfaces, API behavior, and error handling](references/interfaces-api.md) and [generated API operations](references/api-operations.md)
- [Networking, domains, proxies, and scaling](references/networking-scaling.md)
- [PostgreSQL](references/postgresql.md), [MySQL](references/mysql.md), [MongoDB](references/mongodb.md), and [Redis](references/redis.md)
- [Blob Storage](references/blob-storage.md)
- [AI Gateway and Cubic](references/ai-gateway-cubic.md)
- [Observability and incident evidence](references/observability-incidents.md)
- [Security, scopes, and access management](references/security-access.md)
- [Snapshots, recovery, billing, and capacity](references/snapshots-dr-billing.md)
- [Operational runbooks](references/runbooks.md)
- [Templates](references/templates.md) and [evaluation scenarios](references/evaluation-scenarios.md)
- [Provider announcements and verification notes](references/provider-changelog.md), [source registry](SOURCES.md), and [this skill's changelog](CHANGELOG.md)

Refresh evidence with scripts/refresh_sources.py when the source baseline is stale. Use [script instructions](scripts/README.md) for source refresh, link validation, and deployment-package preflight.

