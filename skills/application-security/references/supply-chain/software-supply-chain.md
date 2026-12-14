# Software supply-chain security

The software supply chain includes source contributors, repositories, review workflows, dependencies, registries, build runners, reusable workflows, signing identities, build provenance, release channels, deployment tools and operators. Model each party that can influence source or artifact bytes. A dependency manifest or signed artifact is useful evidence, but neither alone proves trustworthy origin, safe behavior or absence of vulnerabilities.

Apply `INV-02` least privilege, `INV-06` defense in depth, `INV-11` credential confidentiality, `INV-12` cryptographic integrity, `INV-14` evidence-based verification and `INV-15` no silent security bypass.

## Inventory and decision process

1. Enumerate direct, transitive, development, build, plugin, container, model, action and dynamically fetched dependencies. Record ecosystem, name, exact version/digest, source/registry, license metadata, owner, use path and update mechanism. Preserve lockfiles or equivalent resolution evidence where the ecosystem supports them.
2. Verify package/artifact integrity using the ecosystem's supported signature/checksum/trusted-publishing capabilities. Pin inputs when mutable references materially affect the build; choose a pinning mechanism operators can maintain and update.
3. Generate an SBOM for the artifact actually shipped, with format, tool/version, scope and completeness limitations. Compare SBOM to lock/build inputs and runtime images. An SBOM is inventory, not attestation of safety.
4. Bind artifact digest to build provenance. Verify who built it, from which source revision and dependencies, using which builder/parameters, and whether the signer/identity is authorized. Separate source approval, build execution and release authorization.
5. For a CVE/advisory, record affected component and version evidence; whether present in the shipped artifact; reachable code/path and configuration; attacker preconditions; existing mitigations; exploit maturity; business impact; patch/mitigation plan. Keep presence, reachability, exploitability and remediation state as distinct facts.
6. Use authoritative vulnerability data and time-stamped context: CVE/CWE, vendor advisory, OSV ecosystem records, CISA KEV exploitation status, CVSS vector/version and EPSS date/model estimate. CVSS expresses severity characteristics; EPSS estimates exploitation probability; neither alone decides organizational risk. KEV listing raises urgency but does not establish that a particular deployment is exploitable. Absence from KEV/scanners is not proof of safety.
7. Patch through tested dependency updates, monitor disclosure channels, and keep an owner and deadline. If a vulnerable component cannot yet be removed, preserve exposure analysis, mitigations, monitoring, acceptance authority, residual risk and review date.

## Requirements

### ASR-SUPPLY-001 — Shipped software has traceable component inventory

- **Description:** A release process SHOULD produce an inventory of shipped software components and MUST retain sufficient resolution/build evidence to identify the exact source and versions that contributed to an artifact. Unresolved dynamic or opaque inputs remain visible as inventory gaps.
- **Justification:** Without an artifact-specific inventory, teams cannot assess exposure, prioritize remediation or prove what was deployed.
- **Threat model:** Vulnerable dependency, dependency confusion, typosquatting, compromised maintainer/registry, transitive malware, unknown runtime component.
- **Scope:** Application releases, containers, mobile bundles, serverless artifacts, plugins, build tooling and AI model/runtime assets where used.
- **Verification:** Rebuild or inspect release artifacts; compare generated SBOM to lockfiles and image contents; test update workflow; review unresolved package sources and license metadata.
- **Evidence:** Artifact digest, SBOM and format, scanner/tool version, manifests/lockfiles, source revision, discrepancies, scope and known blind spots.
- **Normative references:** NIST SSDF SP 800-218; SLSA v1.2; OpenSSF Scorecard; OWASP Top 10:2025 A03 Software Supply Chain Failures.
- **Exception:** Unsupported ecosystems require a bounded manual inventory, accountable owner, migration/visibility plan and review date. A scanner with no findings is not inventory evidence.

### ASR-SUPPLY-002 — Vulnerability triage uses context and preserves uncertainty

- **Description:** Reported dependency vulnerabilities MUST be triaged against artifact/version, code path, reachable conditions, exploit preconditions, impact, available mitigations and source provenance. A vulnerability MUST NOT be dismissed solely because no exploit is known or a scanner says unreachable without reproducible basis.
- **Justification:** Both indiscriminate severity copying and unsupported dismissals produce unsafe prioritization.
- **Threat model:** Known vulnerable component, false negative in dependency analysis, stale exposure judgment, compromised build artifact.
- **Scope:** Direct/transitive dependencies, OS packages, container layers, compiler/runtime/tooling, CI actions/plugins, model artifacts and firmware/library inputs.
- **Verification:** Reproduce resolution and artifact inclusion; inspect code/data flow or feature flags supporting reachability claim; compare vendor/NVD/OSV/CISA KEV records and timestamped EPSS; confirm patch/rebuild/deployment state.
- **Evidence:** Advisory/CVE references, versions and dates, inclusion/reachability proof, attacker preconditions, CVSS vector, EPSS timestamp, mitigation and correction evidence. Severity and confidence remain separate.
- **Normative references:** FIRST CVSS and EPSS specifications; CISA KEV Catalog; MITRE CWE/CVE; NIST SSDF SP 800-218; OSV schema/database.
- **Exception:** A temporary risk acceptance MUST meet `appsec.exception/v1` (`ASR-SUPPLY-002`); it cannot hide a vulnerability or change its classification. Expiry, residual risk and retest are mandatory.

## Build integrity practices

Use isolated, ephemeral or otherwise controlled builders; restrict token scopes, secret exposure and network egress according to the build's trust. Do not run untrusted pull-request code with release credentials. Sign or attest with workload-bound identities and verify signatures at consumption. Protect release metadata and prevent artifact substitution between test, approval and deploy. Trusted publishing and provenance can fail through wrong identity, compromised builder, unreviewed workflow changes, mutable tags or verifier policy gaps; test the whole path.

Tool output remains a source-specific measurement. SCA can miss non-package dependencies, vendored code, dynamic loading, generated artifacts or platform layers. SAST/SCA alerts need triage; absence of alerts is not assurance. Retain tool version, database timestamp, invocation/config, excluded paths and normalization logic.

## Sources checked 2026-12-14

| Source | Version/date and scope | License / use |
| --- | --- | --- |
| [NIST SSDF SP 800-218](https://csrc.nist.gov/pubs/sp/800/218/final) | v1.1 final, February 2022; v1.2 is draft as of 2026-12-14 | U.S. government work; cited and summarized |
| [SLSA specification](https://slsa.dev/spec/v1.2/) | v1.2 approved; supply-chain security levels and provenance guidance | Project specification; cited and summarized |
| [OpenSSF Scorecard](https://github.com/ossf/scorecard) | Rolling project, consulted 2026-12-14; repository health checks | Apache-2.0 project; tool reuse/link only |
| [CISA KEV Catalog](https://www.cisa.gov/known-exploited-vulnerabilities-catalog) | Rolling catalog; retrieve date for each use | U.S. government data; cited |
| [FIRST CVSS](https://www.first.org/cvss/) and [EPSS](https://www.first.org/epss/) | Current versions/data are time-sensitive; validate vector/model/date at triage | FIRST public specifications/data; cited |
| [OWASP Top 10:2025](https://top10.owasp.org/2025/) | 2025 awareness taxonomy; not a complete requirements set | OWASP project license; linked and paraphrased |
