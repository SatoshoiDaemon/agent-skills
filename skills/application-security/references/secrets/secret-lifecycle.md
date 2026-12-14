# Secrets and credential lifecycle

**Scope.** API keys, database credentials, signing/encryption keys, OAuth client credentials, certificates, recovery secrets, tokens, workload identity, and their delivery, rotation, revocation, audit, and incident handling.

## Inventory and classification

Treat a secret as any value whose possession grants authority, decrypts protected data, forges an assertion, or materially lowers a security boundary. Public identifiers, public certificates, and non-secret key metadata are not automatically secrets, but may still be sensitive. Inventory secret name/ID (never its value), owner, purpose, consumers, environment, privilege, issuer/source, storage/delivery path, lifetime/lease, rotation/revocation process, log exposure risk, and incident contact. Classify by impact and privilege so a read-only test key is not handled like a production signing key, while ensuring that a “low-risk” secret cannot reach production authority.

## Storage and delivery boundaries

Do not place real secrets in source code, distributed client bundles, mobile binaries, browser storage, test fixtures, screenshots, examples, command history, telemetry, bug reports, or documentation. A secret embedded in a public application is public, even if obfuscated, encrypted with a key shipped alongside it, or delivered after startup. Environment variables may be a practical runtime injection mechanism in some platforms, but can leak through process inspection, crash reports, diagnostics, child processes, or deployment configuration; compare the actual exposure model and platform facilities.

Use a secret manager, KMS/HSM, workload identity, or platform credential facility when it gives a meaningful access boundary and can be operated safely. There is no universal provider requirement. A small single-host system may have fewer risks with tightly permissioned local secret material than with a poorly configured multi-service vault. Choose based on owner separation, audit, availability, rotation, isolation, recovery, and operator capacity. Keep development/test/production identities separate and make production credentials unavailable to untrusted build/test code.

Deliver a secret only to the workload that needs it, over an authenticated and protected channel or a platform injection primitive. Scope read and use permission narrowly by identity, environment, purpose, resource, action and duration. Prefer short-lived, renewable/rotatable credentials and native workload identities when the platform safely binds them to the workload; ensure issuer audience and role conditions are explicit. A vault does not fix an overprivileged workload role or an application that prints the secret.

## Lifecycle, rotation, revocation, and incident response

Create/generate credentials with a trusted platform or CSPRNG, assign a stable owner and purpose, and distribute only through the approved path. Rotation intervals should reflect privilege, exposure, provider lease policy, cryptoperiod or protocol limit, expected compromise window, and operational risk; avoid arbitrary calendar rotation that causes outages without reducing practical risk. Suspected exposure triggers immediate containment, revoke/rotate, audit for use, affected-data/session review, and incident handling. Distinguish routine rotation from compromise: the latter may require revoking dependent tokens and re-encrypting or re-signing data/material, not only issuing a new secret.

For systems that support overlapping credentials, use staged rotation: create new value; authorize and deploy it to intended consumers; verify successful use; then revoke the old value; monitor and clean up. For single-credential systems, use an orchestrated change with explicit rollback/recovery; do not assume the old credential remains valid. Test rotation under retries, partial deployment, concurrent consumers, and provider outage. For key material, retain retired keys only for necessary decrypt/verification operations under reduced access, not for creating new ciphertext/signatures; respond to compromise with migration appropriate to the material and threat model.

Inventory and scan history matter. If a real credential was committed or distributed, deleting the latest file does not revoke it or remove copies from history, forks, caches, release artifacts, logs, or clients. Revoke it, determine scope and observed use, rotate dependent credentials, sanitize history/artifacts only through approved repository procedures, and record residual copies. Automated scanners are candidate detectors; detector silence is not proof that no secret exists.

## Logging and tooling hygiene

Never log raw credentials, authorization headers, cookies, token bodies, secret-manager responses, signing keys, passwords, recovery codes, or full sensitive request/response payloads. Redact before formatting, not after serializing to a logger that may retain the unredacted object. When correlation is needed, use a non-secret stable identifier or a keyed one-way fingerprint with a distinct log key and bounded retention. Error messages should identify the secret reference/provider and operation class without reproducing the secret, partial secret, or a reversible encoding.

Secret scanners should report file/path, line/range, rule, confidence, and a fixed redaction marker; do not print matched values or surrounding source by default. Accept allowlists only as narrow path/rule/fingerprint entries with owner and expiry, and retain enough evidence to review without storing the secret. Heuristic findings must be classified as `heuristic_suspicion`; confirm locally without copying secret material into the report. Do not run TruffleHog or another verifier that contacts a remote service unless that egress is explicitly within scope; use offline verification or state `not_verified`.

## Requirements

### ASR-SECRET-001 — Keep credentials confidential and out of clients/logs

- **Description:** Production credentials MUST NOT be embedded in source, distributed client code, fixtures, or logs. Secret processing MUST redact values from tool output, errors, reports, telemetry, and support artifacts.
- **Justification:** Credential disclosure turns code, release, log, or support-data access into direct account/service compromise and can make an otherwise contained incident persistent.
- **Related threat model:** Repository leak, client extraction, CI/build log exposure, telemetry exposure, compromised support system, secret scanner output leak.
- **Scope:** All production credentials and cryptographic secrets, all client-distributed artifacts, logs/errors/observability, code review, test data, and local security tooling.
- **Verification:** Scan tracked and built artifacts using safe redacted output; inspect logging/error call paths; run synthetic canary-secret tests and ensure no full/partial match is emitted; review client source/maps/bundles.
- **Expected evidence:** Scanner name/version/config and redacted result; sanitized source/artifact inspection; synthetic test output; log pipeline and access/retention configuration; proof of revocation if exposure occurred.
- **Normative references:** OWASP ASVS 5.0.0 V13.3 secret-management controls; OWASP Secrets Management Cheat Sheet; OWASP Logging Cheat Sheet; platform documentation for the chosen delivery mechanism.
- **Exceptions:** No exception for a real production credential in public/client-distributed code or raw logs. A local-only synthetic secret may be permitted if clearly marked, nonfunctional outside the lab, and unable to reach real systems.

### ASR-SECRET-002 — Bound secret access and lifecycle to workload need

- **Description:** A workload MUST receive only credentials required for its declared function, environment, and lifetime. Each production secret MUST have an owner, purpose, consumer scope, and tested creation/rotation/revocation procedure; a suspected exposure MUST trigger revocation or an explicitly documented containment action.
- **Justification:** Broad and long-lived credentials increase blast radius, conceal the source of misuse, and prolong access after compromise.
- **Related threat model:** Stolen static credentials, lateral movement, environment crossover, orphaned credential, shared admin identity, rotation outage, compromised workload.
- **Scope:** Human and service credentials, tokens, certificates, keys, workload identity policies, secret manager access, backups, and environment configuration.
- **Verification:** Compare runtime identity policy to the least-authority operation inventory; test credential isolation across environments; execute routine rotation and compromise revocation drills; inspect orphan/age/usage inventory.
- **Expected evidence:** Sanitized secret inventory and ownership; IAM/policy output; workload-identity binding and audience; rotation/revocation exercise with time-to-revoke; audit event for access.
- **Normative references:** OWASP ASVS 5.0.0 V13.3; NIST SP 800-57 Part 1 Rev. 5 for cryptographic keying material; OWASP Secrets and Key Management Cheat Sheets; vendor/platform identity documentation when applicable.
- **Exceptions:** A static or shared credential requires a formal exception naming exact consumers, maximum scope, owner, residual risk, compensating monitoring, replacement milestone, and review/expiry date. No broad “shared secret” exception may cover unrelated workloads or environments.

## Sources and version/licensing record

Research checked **2026-12-14**. Statements are paraphrased, not copied.

| Source | Version/date and scope | License/rights note |
| --- | --- | --- |
| [OWASP Secrets Management Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html) and [Logging Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html) | Living Cheat Sheet Series pages, accessed 2026-12-14; secret lifecycle, access control, rotation, and log hygiene. | CC BY-SA 4.0; paraphrased and linked. |
| [OWASP ASVS 5.0.0](https://github.com/OWASP/ASVS/releases/tag/v5.0.0_release) | Stable release May 2025; V13.3 secret-management controls. | CC BY-SA 4.0; this skill names control IDs and paraphrases. |
| [NIST SP 800-57 Part 1 Rev. 5](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final) | Final May 2020; cryptographic key lifecycle and protection. | NIST publication; generally U.S. public domain, subject to third-party-material notices and source credit. |
| Platform identity and secret-store documentation | Vendor/version is deployment-specific; consult the official documentation for the exact implementation and date of assessment. | Vendor licensing applies; this document does not reproduce provider documentation. |
