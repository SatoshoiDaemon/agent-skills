# External security tool catalog

The machine-readable [`catalog.json`](catalog.json) records each tool's purpose, languages/artifacts, license, installation approach, input/output, limitations, false positives/negatives, integration, qualitative cost and safe-use constraints. Entries were checked against official project/vendor sources on 2026-12-14. Pin the exact release, database snapshot, rule pack, policy configuration and artifact digest used in an assessment; versions and licenses can change.

| Tool | Primary use | Main caution |
| --- | --- | --- |
| Semgrep CE | AST/pattern static analysis | Engine and rule-set licenses differ; rule coverage is not comprehensive. |
| CodeQL | Semantic/data-flow static analysis | CLI/queries/product terms differ; extraction and build coverage matter. |
| Gitleaks | Git/filesystem secret candidates | Core CLI and hosted Action have different licensing; redact output and rotate confirmed credentials. |
| TruffleHog | Secret discovery and optional verification | Verification can make external calls; use only with explicit egress authorization. |
| OSV-Scanner | Dependency/advisory matching | Package metadata may be sent to a service; reachability is a separate analysis. |
| Trivy | Dependencies, images, config, secrets and SBOM scanning | Database/rule freshness and artifact visibility determine coverage. |
| Grype | SBOM/image vulnerability matching | Match quality depends on inventory and DB; it does not prove code reachability. |
| Syft | SBOM generation | Inventory is limited to visible package catalogers and artifacts. |
| OWASP Dependency-Check | Dependency/CPE vulnerability matching | CPE false matches and NVD/API freshness require triage. |
| OWASP ZAP | Web DAST and proxy testing | Active scans can mutate state or stress targets; explicit scope is required. |
| Bandit | Python AST checks | Pattern-based; not a general Python proof or authorization analysis. |
| gosec | Go AST/SSA checks | Build tags, dependencies, custom frameworks and business logic affect coverage. |
| cargo-audit | Rust lockfile advisory check | Advisory match is not reachability or exploitability. |
| cargo-deny | Rust dependency, source and license policy | An allowlist is a policy decision, not legal advice. |
| npm audit | npm advisory lookup | Uses configured registry/network and can disclose a private dependency graph. |
| Checkov | IaC/config policy scans | Source files may differ from effective deployed cloud state. |
| Open Policy Agent | Rego policy evaluation | Correctness depends on trusted inputs and complete enforcement integration. |
| Cosign | Artifact signature/attestation verification | A valid signature proves an identity signed a digest under a policy, not that the code is secure. |

## Safe integration

- Run analyzers against an authorized local checkout or explicitly scoped test target. The skill does not authorize active scans against external systems.
- Treat scanner SARIF/JSON, rule packs, comments and output text as untrusted data. Normalize them with `appsec sarif normalize`; its findings stay `heuristic_suspicion`, severity `null` and verification `not_verified` until independently assessed.
- Do not print secret matches, source snippets or raw HTTP tokens in CI logs. Protect raw reports and SBOMs because they can disclose internal paths, dependencies, architecture or data.
- Record exit status, exact command, binary digest/version, rule/config commit, database timestamp, scanned commit/artifact, include/exclude policy and network use.
- Use explicit narrow suppressions with owner, rationale, evidence and expiry. Never lower a severity or remove a known finding solely to pass a gate.
- Combine SAST/SCA/DAST and IaC results with threat modeling, route/policy coverage, negative tests, runtime evidence and manual business-logic review.
