# CI/CD supply-chain security

## Treat CI as a privileged production system

Pipeline definitions execute code and can access source, package registries, signing services, deployment targets, and credentials. Model actors and trust boundaries: maintainers, forks, merge requests, dependency scripts, workflow actions/plugins, reusable templates, runners, cache/artifact stores, and production identities. A green test status does not establish that the pipeline was trusted or the shipped bytes match those tests.

## Least privilege and ephemeral identity

Grant read-only source permissions by default, then add only the exact job permissions required. Keep pull-request validation separate from privileged release/deployment jobs. Avoid exposing secrets to untrusted code, including via indirect jobs, artifacts, caches, logs, command injection, and persistent workspaces. Prefer short-lived OIDC/workload identity federation over long-lived cloud keys when the target provider supports it. Bind trust to immutable repository/project identity plus expected branch, environment, workflow/job, audience, and issuer claims; do not allow broad wildcard subjects without an explicit analysis.

Protect production environment policy outside code that the same untrusted change can freely modify. Use required reviewers/approvals, branch/tag policy, protected identities, and serialized deploys as applicable. A YAML-defined `if` alone is not a permission boundary. Review whether a contributor can edit the workflow, choose a runner label, alter a called workflow, or invoke a privileged event to bypass assumptions.

## Third-party actions, plugins, and templates

Pin dependencies to immutable revisions where supported; review changes and transitive dependencies, establish an allowlist or internal mirror as appropriate, and keep an inventory/update process. A pinned revision limits mutable-reference substitution but does not prove code is safe. Restrict action/plugin tokens and secrets; treat marketplace verification or popularity as identity/context signals, not security review.

## Runners and caches

Prefer disposable, isolated execution for untrusted code. Do not allow public fork builds to execute on a runner with reusable credentials, privileged network access, persistent sensitive workspace, or write access to another workload. A self-hosted runner is a compute placement choice, not an automatic security improvement or a zero-cost runner. Bound outbound network and isolate signing/deploy jobs from normal build jobs. Treat shared caches and artifacts as potential cross-run data channels; prevent untrusted jobs from writing state consumed by trusted release jobs.

## Artifact integrity, SBOM, and provenance

Tie each release to immutable artifact digest, source revision, build definition, dependency/toolchain set, and builder identity. Generate appropriate SBOMs for shipped artifacts and retain provenance/attestations where the threat model or consumer needs them. Validate signature and provenance policy at the consumer/deployment boundary; merely producing an attestation does not make a deployment verify it. SLSA levels are scoped guarantees, not universal certification. Signing keys and attestation authority must not be reachable from arbitrary pull-request build steps.

## Audit cadence

Run change-triggered security checks for rapid feedback and schedule independent scans where advisory data or dormant repositories can change without a commit. Give each audit an owner, coverage, expected compute, acceptable detection lag, evidence retention, and failure behavior. Do not suppress an audit to meet compute limits without an explicit decision that preserves required security coverage.

Sources: [NIST SSDF and SLSA](../../SOURCES.md#principles-delivery-and-measurement), [SLSA/Sigstore/SPDX/CycloneDX and provider identity docs](../../SOURCES.md#supply-chain-integrity-and-identity), and [runner security guidance](../../SOURCES.md#runners-deployment-and-provider-implementations).
