# Sources and scope

Research checked on **2026-12-13**. This bibliography prioritizes standards, primary research, and official product documentation. Product pages are evidence for the behavior of that named product and service/version; they are not universal engineering rules. Pricing, feature availability, syntax, quotas, runner images, and plan limitations change. Recheck the exact provider, plan, region, self-managed version, and runtime before making an operational or financial decision.

No third-party workflow configuration or substantial documentation text is reproduced here. The Olympus case study is an independent static analysis of user-supplied files. The skill's tool adapter currently targets GitHub Actions only; links to other products below are reading references, not claims of parser or adapter support.

## Principles, delivery, and measurement

| Source | Scope and caveat |
| --- | --- |
| [DORA — Continuous delivery](https://dora.dev/capabilities/continuous-delivery/) | DORA's definition of continuous delivery, deployability, fast feedback, and outcomes. Research findings are contextual relationships, not guarantees that a single practice causes an outcome. |
| [DORA — Software delivery performance metrics](https://dora.dev/guides/dora-metrics/) | Current guidance on change lead time, deployment frequency, change failure rate, failed deployment recovery time, and deployment rework rate. Measure per application/service and over time; avoid ranking unlike teams. |
| [NIST SP 800-218, Secure Software Development Framework](https://csrc.nist.gov/pubs/sp/800/218/final) | Secure development practices including protecting software, producing well-secured releases, and responding to vulnerabilities. Apply the profile and rigor appropriate to the organization and system. |
| [OpenTelemetry — CI/CD observability semantic conventions](https://opentelemetry.io/docs/specs/semconv/cicd/) | Emerging semantic conventions for CI/CD pipeline, task, and worker telemetry. Check the convention stability status before adopting field names as durable contracts. |
| [GitLab — Backwards compatibility across updates](https://docs.gitlab.com/development/multi_version_compatibility/) | Concrete example of compatible rolling upgrades and expand/contract database changes in a large distributed application. This reflects GitLab's architecture, not a universal migration recipe. |
| [GitLab — Deployments and rollback](https://docs.gitlab.com/ci/environments/deployments/) | GitLab environment deployment and rollback behavior; verify the job script's actual rollback semantics. |

## Build, cache, and dependency modeling

| Source | Scope and caveat |
| --- | --- |
| [Bazel — Remote caching](https://bazel.build/remote/caching) | Remote action/result caching and cache deployment considerations. Correct cache keys, reproducible actions, and access control remain the build owner's responsibility. |
| [Bazel — Hermeticity](https://bazel.build/basics/hermeticity) | Build isolation from undeclared host state. Hermeticity is a property of inputs and execution, not an effect guaranteed by choosing a particular CI product. |
| [Bazel — Remote execution](https://bazel.build/remote/rbe) | Remote execution and cache relationship in Bazel. This is a Bazel-specific implementation reference. |
| [Git — `git diff`](https://git-scm.com/docs/git-diff) | Source-control diff and merge-base semantics relevant to changed-file selection. The CI provider's comparison base and diff limits still apply. |
| [npm — `npm ci`](https://docs.npmjs.com/cli/commands/npm-ci/) | Clean CI installation from a lockfile, with failure on manifest/lockfile mismatch. Equivalent commands and lockfile semantics vary by package manager. |
| [GitHub Actions — Dependency caching](https://docs.github.com/en/actions/concepts/workflows-and-actions/dependency-caching) | GitHub cache behavior, cache versus artifact use, and cache poisoning considerations. Do not treat a cache as authoritative build output. |
| [GitLab — Caching in CI/CD](https://docs.gitlab.com/ci/caching/) | GitLab cache semantics and runner-specific behavior. Cache availability is best effort; artifact persistence has different semantics. |
| [CircleCI — Caching](https://circleci.com/docs/guides/optimize/caching/) | CircleCI cache keys, save/restore behavior, and configuration. Verify current cloud/server differences. |
| [Buildkite — Caching](https://buildkite.com/docs/pipelines/best-practices/caching) | Buildkite cache guidance for hosted and self-hosted agents. Storage and agent implementation determine scope and lifecycle. |

## Supply-chain integrity and identity

| Source | Scope and caveat |
| --- | --- |
| [SLSA v1.2 — Build track](https://slsa.dev/spec/v1.2/build-track-basics) | Approved SLSA build-track levels and provenance expectations as of the research date. A level describes specific guarantees; it is not a general security score. |
| [SLSA v1.2 — Build requirements](https://slsa.dev/spec/v1.2/build-requirements) | Normative requirements for artifact provenance completeness, authenticity, and accuracy. Use the versioned specification, not a draft URL, for compliance claims. |
| [in-toto Attestation Framework](https://github.com/in-toto/attestation) | Attestation statement and predicate framework. Format validity alone does not establish a trusted identity, trustworthy builder, or policy-satisfying provenance. |
| [Sigstore Cosign — Signing containers](https://docs.sigstore.dev/cosign/signing/signing_with_containers/) and [verification](https://docs.sigstore.dev/cosign/verifying/verify/) | Signing and validating OCI container images and attestations. Verification policy must constrain identity, issuer, artifact digest, and relevant predicate claims. |
| [SPDX specifications](https://spdx.dev/specifications/) | SPDX standard and specification downloads for SBOM and software supply-chain data. Select a format version supported by consumers. |
| [CycloneDX specification](https://cyclonedx.org/specification/overview/) | CycloneDX SBOM and related BOM specifications. Select a version and profile that downstream tools accept. |
| [GitHub — Artifact attestations](https://docs.github.com/en/actions/concepts/security/artifact-attestations) | GitHub's attestation feature and provenance model. Availability varies by repository visibility and plan; attestations require consumer-side verification. |
| [GitHub — Workflow dependency lockfiles](https://docs.github.com/en/actions/concepts/security/workflow-dependency-lockfiles) | Pinning GitHub Actions dependencies, including transitive action dependencies. Reusable workflow calls and other build inputs have separate coverage. |
| [GitLab — Connect to cloud services with OIDC](https://docs.gitlab.com/ci/cloud_services/) | GitLab job ID tokens and cloud identity federation. Trust must be constrained by claims and environment/repository policy. |
| [Microsoft — Workload identity federation for Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/library/connect-to-azure) | Azure Resource Manager service connection federation. Issuer behavior and deprecation schedules are version/date specific. |
| [CircleCI — OIDC tokens in jobs](https://circleci.com/docs/guides/permissions-authentication/openid-connect-tokens/) | CircleCI job OIDC token claims and federation flow. Pin trust to the expected organization, project, pipeline/job and branch claims available to the target identity provider. |
| [Buildkite — OIDC](https://buildkite.com/docs/pipelines/security/oidc) | Buildkite OIDC token claims for third-party federation. Keep trust conditions narrowly scoped. |

## Runners, deployment, and provider implementations

| Source | Scope and caveat |
| --- | --- |
| [GitHub — Secure use reference](https://docs.github.com/en/actions/reference/security/secure-use) | GitHub Actions threat guidance, permissions, untrusted input, and pinning. Product-specific; recheck current syntax and features. |
| [GitHub — Self-hosted runner security](https://docs.github.com/en/actions/reference/security/secure-use#hardening-for-self-hosted-runners) | Risks of persistent self-hosted runners and untrusted workflow execution. Runner ownership does not itself provide isolation. |
| [GitLab — Runner security](https://docs.gitlab.com/runner/security/) | GitLab Runner security model, executor isolation, and trust boundaries. Isolation depends on executor and configuration. |
| [Jenkins — Securing builds](https://www.jenkins.io/doc/book/security/securing-builds/) and [controller isolation](https://www.jenkins.io/doc/book/security/controller-isolation/) | Jenkins controller/agent separation, untrusted jobs, and build isolation. Plugins and local configuration materially affect behavior. |
| [Azure Pipelines — Microsoft-hosted agents](https://learn.microsoft.com/en-us/azure/devops/pipelines/agents/hosted) and [self-hosted agents](https://learn.microsoft.com/en-us/azure/devops/pipelines/agents/agents) | Agent lifecycle and available hosting models. Pricing and image contents vary by plan and time. |
| [CircleCI — Self-hosted runner overview](https://circleci.com/docs/runner/runner-overview/) | CircleCI self-hosted runner model. Exact isolation/capacity and operational duties depend on executor and host setup. |
| [Buildkite — Security overview](https://buildkite.com/docs/platform/security) and [agent architectures](https://buildkite.com/docs/agent/reference-architectures) | Responsibility split and hosted/self-hosted agent patterns. Treat sample reference architectures as patterns to adapt, not requirements. |
| [Kubernetes — Deployments](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) | Kubernetes RollingUpdate and Recreate semantics. Does not provide a complete canary or blue/green deployment controller by itself. |
| [AWS Well-Architected — Employ and test safe deployment strategies](https://docs.aws.amazon.com/wellarchitected/latest/framework/ops04-bp01.html) | Fault-isolated rollout, health checks, bake time, rollback, and recovery practices. Examples are AWS guidance; principles still need workload-specific adaptation. |
| [AWS Well-Architected — Deployment approaches](https://docs.aws.amazon.com/wellarchitected/latest/serverless-applications-lens/deployment-approaches.html) | Trade-offs among all-at-once, blue/green, and canary for AWS serverless applications. Not a universal cost or suitability ranking. |
| [OpenGitOps principles](https://opengitops.dev/) | Declarative, versioned, automatically pulled, and continuously reconciled desired state. It defines principles, not a specific product architecture. |
| [OpenFeature specification](https://openfeature.dev/specification/) | Vendor-neutral feature flag evaluation API. It does not prescribe rollout policy, experiment design, or provider operations. |

## Provider references

These are orientation links, not an assertion that this skill parses or validates all of them. Check the provider's live reference for each change.

| Provider | Useful official entry points |
| --- | --- |
| GitHub Actions | [Workflow syntax](https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax), [reusable workflows](https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows), [concurrency](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-workflow-concurrency), [usage/billing](https://docs.github.com/en/billing/concepts/product-billing/github-actions), [runner pricing](https://docs.github.com/en/billing/reference/actions-runner-pricing), [path filters](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/trigger-a-workflow) |
| GitLab CI/CD | [YAML reference](https://docs.gitlab.com/ci/yaml/), [pipeline efficiency](https://docs.gitlab.com/ci/pipelines/pipeline_efficiency/), [CI/CD components](https://docs.gitlab.com/ci/components/), [compute minutes](https://docs.gitlab.com/ci/pipelines/compute_minutes/) |
| Jenkins | [Pipeline syntax](https://www.jenkins.io/doc/book/pipeline/syntax/), [agents](https://www.jenkins.io/doc/book/using/using-agents/), [credentials](https://www.jenkins.io/doc/book/using/using-credentials/) |
| Azure Pipelines | [Key concepts](https://learn.microsoft.com/en-us/azure/devops/pipelines/get-started/key-pipelines-concepts), [YAML schema](https://learn.microsoft.com/en-us/azure/devops/pipelines/yaml-schema/), [approvals and checks](https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals), [parallel-job licensing](https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs) |
| CircleCI | [Configuration reference](https://circleci.com/docs/reference/configuration-reference/), [parallelism and test splitting](https://circleci.com/docs/guides/optimize/parallelism-faster-jobs/), [credits](https://circleci.com/docs/guides/plans-pricing/credits/), [OIDC](https://circleci.com/docs/guides/permissions-authentication/openid-connect-tokens/) |
| Buildkite | [Pipeline dependencies](https://buildkite.com/docs/pipelines/configure/depends-on), [concurrency](https://buildkite.com/docs/pipelines/configure/workflows/controlling-concurrency), [hosted agents](https://buildkite.com/docs/agent/buildkite-hosted), [pricing](https://buildkite.com/docs/platform/pricing-and-plans) |

## Pricing observations

Provider billing examples are intentionally not hard-coded into this skill's default 2,000-minute budget. The same phrase “minute” can mean wall-clock job runtime, rounded billable minutes, credits, vCPU-minutes, or a self-hosted compute charge. As checked on 2026-12-13: GitHub documents per-job rounding and OS multipliers for hosted runner usage; GitLab documents `duration / 60 × cost factor` for applicable instance runners; CircleCI charges credits by resource class and other usage; Buildkite hosted agents meter vCPU-minutes. These are not directly interchangeable. See [GitHub usage](https://docs.github.com/en/actions/how-tos/monitor-workflows/view-job-execution-time), [GitLab compute minutes](https://docs.gitlab.com/ci/pipelines/compute_minutes/), [CircleCI credits](https://circleci.com/docs/guides/plans-pricing/credits/), and [Buildkite hosted agents](https://buildkite.com/docs/agent/buildkite-hosted). Model the user's stated minute budget separately from provider currency and total cost of ownership.

## Local tool dependency licenses

| Dependency | Scope | License/source |
| --- | --- | --- |
| [PyYAML 6.0.3](https://pypi.org/project/PyYAML/6.0.3/) | Runtime dependency for safe YAML parsing in the GitHub Actions adapter. | MIT license; pinned in `scripts/requirements.txt`. |
| [jsonschema 4.26.0](https://pypi.org/project/jsonschema/4.26.0/) | Test-only dependency used to validate JSON Schema contracts. It is not required by the CLI. | MIT license; pinned in `tests/requirements.txt`. |

This skill's analyzer and simulator code is original. Olympus fixtures are sanitized, reduced topology representations of user-supplied workflows, not copied source workflow files. Documentation references link to source material rather than reproducing provider documentation.
