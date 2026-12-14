# Cryptographic controls

**Scope.** Cryptographic use in application code and protocols: key generation/derivation, confidentiality, integrity, signatures, randomness, TLS, key inventory, and lifecycle. This document is not a cryptographic implementation recipe or a compliance attestation.

## Start from the security property and lifetime

For each use, state the data/claim, attacker capability, required properties (confidentiality, integrity, origin authentication, non-repudiation where relevant, or key establishment), lifetime, trust endpoints, volume, failure behavior, and migration constraint. Select a maintained implementation of a standardized protocol or construction appropriate to that purpose. Prefer platform and framework APIs that own nonce formatting, parameter encoding, certificate path handling, and constant-time primitives. Do not write production cipher, MAC, hash, signature, key-exchange, password-hashing, or random-number-generation implementations.

Separate primitive terms:

- Encryption provides confidentiality only to the extent the key remains secret. Integrity is required separately unless using an authenticated-encryption construction.
- AEAD authenticates ciphertext and associated data. It does not authorize the caller and does not hide metadata outside the authenticated inputs.
- A cryptographic hash is unkeyed and does not prove authenticity. A MAC authenticates under a shared key; a digital signature authenticates under a private key and can be verified publicly.
- Password hashing is intentionally expensive and is distinct from a general-purpose hash or key derivation for uniformly random keys. See [identity guidance](../authentication/identity-and-authentication.md).
- A KDF derives purpose-separated key material from appropriate input; it cannot make a weak password or compromised source key strong by itself.

## Safe use and failure behavior

Use cryptographic randomness from the supported operating system/runtime CSPRNG for keys, salts, challenges, nonces where the selected construction requires randomness, reset tokens, and other bearer secrets. Never seed a security generator from timestamps, counters alone, user input, or a general-purpose PRNG. Use the library's constant-time comparison for secret verifiers where a comparison is exposed; avoid error or timing paths that reveal prefix matches, key existence, or decrypted content.

For AEAD, follow the construction's nonce/IV requirements exactly. With AES-GCM, nonce uniqueness under one key is critical; random nonces are not a substitute for enforcing the applicable usage bounds and collision risk across all instances sharing a key. A distributed deployment must account for restart, concurrency, replication, and region collisions. Use a maintained library and an explicit nonce allocation strategy with tested limits. If nonce uniqueness cannot be guaranteed, choose a misuse-resistant construction where the maintained protocol/library supports it and the threat model allows it. Never reuse a nonce/key pair. Reject malformed tags and release no unauthenticated plaintext to callers; do not continue with partially decrypted data after authentication failure.

Bind ciphertext to its intended context using authenticated associated data where appropriate, such as object identity, record version, tenant, and purpose. Version ciphertext formats and preserve a controlled key identifier; never let untrusted metadata select arbitrary keys or algorithms. Integrity protection does not itself prove that data belongs to the current tenant or user: re-check authorization after decrypting.

For asymmetric operations, use standardized key formats/protocols and safe library APIs. Avoid encrypting arbitrary data directly with public-key cryptography; use a maintained hybrid/envelope scheme. Verify signature purpose, algorithm, key identity, canonicalization/encoding, and all covered fields. A valid signature over the wrong representation, issuer, or context is not sufficient authorization. Protect against signature replay with a transaction ID, audience, expiry, sequence, or other protocol-defined binding where needed.

## Algorithm and protocol selection

Do not create a permanent universal allowlist of algorithms in a skill. Select from current protocol standards, authoritative transition guidance, maintained implementation support, jurisdiction/sector constraints, interoperability, and data confidentiality lifetime. Check for current errata, deprecation, security advisories, library support, and algorithm agility at design and release. Do not use broken/obsolete algorithms for new security protection; if legacy compatibility needs verification/decryption, isolate it, mark it as legacy use, prevent it from protecting new data, and schedule migration with risk evidence.

TLS protects a channel only if identity validation is correct. Rely on a maintained TLS stack, preserve default certificate and hostname validation, select supported protocol configuration under current applicable guidance, and test the path through proxies, service meshes, mobile trust stores, and certificate rotation. Never disable certificate validation, accept all hostnames, or downgrade to plaintext to “fix connectivity.” If a private CA or pinning policy is required, define issuance, rotation, recovery, and rollback; a stale pin can become an availability failure or force unsafe fallback.

The active standard reference changed recently: RFC 9846 (July 2026) obsoletes TLS 1.3 RFC 8446, while RFC 10015 (July 2026) updates BCP 195/RFC 9325 for TLS/DTLS 1.2 key exchanges. NIST SP 800-52 Rev. 2 remains published and NIST announced a planned revision in November 2026. Record the exact client/server policy and source version used rather than copying an older cipher list.

## Key management and data lifecycle

Maintain an inventory with key ID, owner, purpose, algorithm/profile, strength source, storage boundary, consumers, authorized principals, creation/activation/retirement dates, rotation/revocation procedure, dependent data, backup/recovery, and compromise response. Protect key metadata as well as bytes. Separate keys by purpose and environment; do not reuse a key for encryption, signing, and MAC unless a protocol explicitly defines that derivation. Keep keys separate from the data they protect when the architecture can provide meaningful isolation.

Envelope encryption can separate data keys from key-encryption keys: the data-encryption key (DEK) protects records, and a key manager/KMS/HSM-backed key-encryption key (KEK) wraps DEKs. Store a key ID and required non-secret metadata with each ciphertext; retrieve only an authorized key version. Envelope encryption does not protect plaintext in a compromised application process and adds key-service availability, access policy, quota, and rotation concerns. Encrypting a key with another key in the same exposed configuration file does not create a useful trust boundary.

Plan rotation and compromise separately. Normal rotation should stop using the retiring key for new encryption/signing while preserving tightly scoped decryption/verification capability for existing records as required. Compromise requires revocation and impact analysis, replacement, re-encryption/re-signing where feasible, affected-token/session revocation, and evidence of completed migration; simple rewrapping does not protect ciphertext already copied by an adversary. Retain old verify keys only for the justified verification window. Test backups, restoration, key-service outage, dual-key overlap, and partial migration.

## Requirements

### ASR-CRYPTO-004 — Use maintained cryptographic implementations

- **Description:** Production code MUST use maintained, reviewed library/platform implementations of standardized cryptographic constructions and protocols. It MUST NOT implement proprietary primitives or enable obsolete/weak algorithms for new confidentiality, integrity, authentication, or key establishment.
- **Justification:** Design or implementation mistakes in custom primitives and deprecated choices can invalidate security guarantees while appearing cryptographic.
- **Related threat model:** Offline recovery, forgery, downgrade, side-channel exposure, invalid certificate, algorithm confusion, long-term confidentiality loss.
- **Scope:** Application code, configuration, data formats, TLS clients/servers, token validators, build artifacts, and cryptographic dependencies.
- **Verification:** Inventory call sites, dependencies, algorithms and protocol profiles; inspect runtime configuration and library advisories; test negative verification, downgrade rejection, certificate hostname/chain errors, and algorithm allowlist behavior.
- **Expected evidence:** Cryptographic inventory, library/version/configuration, source-to-sink mapping, negative test output, current official policy baseline, and any deprecation migration record.
- **Normative references:** OWASP ASVS 5.0.0 V11; NIST SP 800-131A Rev. 2 (with its revision status checked); current relevant IETF/NIST cryptographic standard for the construction.
- **Exceptions:** No exception for custom production primitives or disabled certificate verification. Legacy compatibility requires a formal, isolated, time-bounded exception that prevents new protection under the legacy mode and includes a migration deadline.

### ASR-CRYPTO-002 — Preserve integrity and nonce/key-use invariants

- **Description:** When a system requires integrity or origin authentication, it MUST use an authenticated construction or a correctly composed standardized MAC/signature. AEAD nonce/IV requirements and key-use limits MUST be enforced across all processes and regions sharing a key. Authentication failure MUST NOT release or act on unauthenticated plaintext.
- **Justification:** Nonce reuse or omitted integrity can allow undetected modification, key recovery, or cross-context ciphertext substitution.
- **Related threat model:** Tampering, nonce collision/reuse, chosen-ciphertext attack, cross-tenant ciphertext swap, replay, parser differential.
- **Scope:** Stored and transmitted encrypted data, signed assertions, encrypted tokens, message queues, replicated writers, and cryptographic error paths.
- **Verification:** Review construction and key/nonce scope; test tampered ciphertext/tag/AAD, key and nonce reuse detection, tenant/record substitution, replay, and no partial plaintext side effect; inject concurrency/restart conditions into nonce allocation.
- **Expected evidence:** Algorithm and format documentation, nonce/key usage accounting, distributed uniqueness strategy, tamper/replay test output, and audited failure behavior.
- **Normative references:** RFC 5116 AEAD interface; NIST SP 800-38D for GCM (publication under revision; check latest status); OWASP Cryptographic Storage Cheat Sheet; OWASP ASVS 5.0.0 V11.
- **Exceptions:** No exception for known nonce reuse or action on unauthenticated plaintext. For unavailable integrity on legacy records, formally scope read-only migration and prevent the legacy form from being treated as trusted input for privileged actions.

### ASR-CRYPTO-003 — Manage keys through a tested lifecycle

- **Description:** Keys that protect production data or authority MUST have an identified owner, purpose, access scope, protection boundary, lifecycle, backup/recovery and compromise procedure. Key rotation or revocation MUST be supported where the security objective requires it.
- **Justification:** Correct algorithms fail operationally when keys are leaked, shared across purposes, irrecoverable, unrotatable, or retained after compromise.
- **Related threat model:** Key theft, insider misuse, environment crossover, service outage, lost key, stale credential, long-term ciphertext exposure.
- **Scope:** Encryption/signing/MAC keys, peppers, TLS private keys, token signing keys, recovery/lookup secrets, and KMS/HSM permissions.
- **Verification:** Review inventory and IAM policy; exercise routine rotation, revocation, backup/restore, KMS outage, key overlap, and compromise runbook using synthetic data; confirm new writes use active key and historical decrypt/verify access is restricted.
- **Expected evidence:** Dated key inventory, owner and purpose, access policy, rotation run, restore result, compromise scenario evidence, and records of key retirement.
- **Normative references:** NIST SP 800-57 Part 1 Rev. 5; NIST SP 800-131A Rev. 2 and revision status; OWASP Key Management and Cryptographic Storage Cheat Sheets; OWASP ASVS 5.0.0 V11.
- **Exceptions:** A legacy key with no automated rotation may be excepted only if bounded to a named dataset/service, access is restricted, residual risk and recovery impact are accepted by an accountable owner, compensating monitoring is active, and a dated migration/review is recorded.

## Sources and version/licensing record

Research checked **2026-12-14**. Guidance is paraphrased; use the original publication and current errata/profile when engineering an implementation.

| Source | Version/date and scope | License/rights note |
| --- | --- | --- |
| [NIST SP 800-57 Part 1 Rev. 5](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final) | Final May 2020; general key-management lifecycle. | NIST publication; generally U.S. public domain, subject to third-party-material notices and source credit. |
| [NIST SP 800-131A Rev. 2](https://csrc.nist.gov/pubs/sp/800/131/a/r2/final) | Final March 2019; transition guidance; Rev. 3 draft history should be checked before adoption. | NIST publication; generally U.S. public domain, subject to notices and source credit. |
| [NIST SP 800-38D](https://csrc.nist.gov/pubs/sp/800/38/d/final) | Final November 2007; GCM/GMAC; NIST planning note states revision underway (checked 2026-12-14). | NIST publication; generally U.S. public domain, subject to notices and source credit. |
| [TLS 1.3, RFC 9846](https://www.rfc-editor.org/rfc/rfc9846.html), [TLS/DTLS recommendations, RFC 9325](https://www.rfc-editor.org/rfc/rfc9325.html), [RFC 10015](https://www.rfc-editor.org/rfc/rfc10015.html), and [Service Identity in TLS, RFC 9525](https://www.rfc-editor.org/rfc/rfc9525.html) | RFC 9846 (July 2026) obsoletes RFC 8446; RFC 10015 (July 2026) updates RFC 9325 and deprecates/discourages TLS/DTLS 1.2 key exchanges; RFC 9525 covers hostname/service identity verification. | IETF Trust terms under BCP 78/RFC 5378; linked and paraphrased. |
| [OWASP Cryptographic Storage](https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html) and [Key Management](https://cheatsheetseries.owasp.org/cheatsheets/Key_Management_Cheat_Sheet.html) | Living Cheat Sheet Series, accessed 2026-12-14; applied crypto and key lifecycle guidance. | CC BY-SA 4.0; paraphrased and linked. |
| [OWASP ASVS 5.0.0](https://github.com/OWASP/ASVS/releases/tag/v5.0.0_release) | Stable release May 2025; V11 cryptography requirements. | CC BY-SA 4.0; this skill names control IDs and paraphrases. |
