# Application data security

Data controls start with a data inventory and purpose, not an encryption checkbox. For each data element, record owner, classification, source, purpose, legal/business basis owner, recipients, tenant scope, retention/deletion rules, replicas, backups, logs, exports, analytics and derived forms. Treat classifications as organizational inputs; no universal classification taxonomy or one encryption method fits every data flow.

Apply `INV-02` least privilege, `INV-03` complete mediation, `INV-10` tenant isolation, `INV-13` data minimization and `INV-14` evidence-based verification.

## Design and enforcement

- **Minimize:** collect and retain only data necessary for a declared purpose. Reduce precision, scope, replication and access. Separate identity data from business data where that measurably narrows blast radius.
- **Access:** combine application authorization with database permissions. Use separate identities for services and migrations, constrain bulk/export access, and ensure database workers preserve tenant/resource context. Row-level security can be defense in depth when policy applies to every access path and connection-pool state is safely reset; table owners, bypass roles, migrations and direct admin access may evade it.
- **Isolation:** derive tenant identity from a verified server-side principal or trusted workload claim, then bind it to every query, cache key, object-store key, export, queue message and search index operation. A tenant ID supplied by a caller is a selector that requires authorization, not evidence of authority. Test reads and writes across tenant IDs and shared aggregation paths.
- **Cryptography:** use well-reviewed storage and transport encryption with key separation, lifecycle, access logging and rotation. Field-level encryption is contextual: it can reduce database disclosure but complicate search, indexing, backups, key rotation and authorization. Encryption does not prevent an authorized but excessive application from reading plaintext.
- **Lifecycle:** include backups, replicas, caches, logs, dead-letter queues, temporary files, exports, support copies, model prompts and observability sinks in retention and deletion analysis. “Delete row” does not prove deletion of copies. State the secure deletion scope and verification limit.
- **Audit and privacy:** log access and changes at a level that supports investigation without duplicating sensitive payloads. Use masking or pseudonymization where appropriate, documenting re-identification risk and key custody. Anonymization is a contextual claim, not a label or a deterministic hash.

## Requirements

### ASR-DATA-003 — Data use and retention are explicit and minimized

- **Description:** Data handling MUST be tied to declared purpose, classification, recipients, retention and deletion behavior. The design SHOULD minimize sensitive fields, copies and precision, and MUST preserve a way to prove which systems and downstream copies are in scope.
- **Justification:** Unnecessary collection and replication expand the attack surface and make authorization, breach response and deletion less reliable.
- **Threat model:** Information disclosure, privacy harm, retention drift, excessive data collection, uncontrolled export.
- **Scope:** Personal, sensitive, tenant, credential, payment, health, business-confidential and model-training/inference data.
- **Verification:** Trace representative fields through code, schemas, event stores, logs, caches, backups and exports; test retention/deletion; inspect masking and access permissions; identify unobserved provider copies.
- **Evidence:** Data inventory/classification, purpose and retention owner, sanitized schema/flow references, deletion test and limitations.
- **Normative references:** OWASP ASVS 5.0.0; NIST CSF 2.0; LGPD (Law 13.709/2018); GDPR (Regulation (EU) 2016/679), where applicable.
- **Exception:** Retention needed for legal or operational purposes requires accountable legal/privacy review, exact fields and systems, basis, access and expiry/review. This technical requirement is not a legal determination.

### ASR-DATA-004 — Tenant context is preserved across all data operations

- **Description:** A multi-tenant system MUST enforce tenant authorization on every read, write, cache, search, queue, export, backup-restore and administrative path that can select tenant data. Tenant context MUST be bound to verified authority and MUST NOT be accepted as an unchecked caller assertion.
- **Justification:** A single omitted query or asynchronous path can expose or corrupt another customer's data.
- **Threat model:** Cross-tenant IDOR/BOLA, confused deputy, stale cache key, background-job context loss, overprivileged database account.
- **Scope:** Any shared data store or service handling more than one tenant, including analytics and support tooling.
- **Verification:** Create two synthetic tenants; test object substitution, omitted tenant filters, pagination, joins, caches, async retries, exports and admin/service paths; test every connection-pool reuse path if database context is session-bound.
- **Evidence:** Tenant-aware permission matrix, test fixture/results, query/policy evidence, database roles, bypass paths and scope limitations.
- **Normative references:** OWASP API Security Top 10 2023 API1/API3; OWASP ASVS 5.0.0; CWE-639; OWASP multi-tenant guidance where applicable.
- **Exception:** Cross-tenant processing is permitted only for a named, authorized operation with explicit principal/purpose, minimum data, audit, separation-of-duty and test evidence. No exception legitimizes incidental cross-tenant access.

## Legal and technical boundary

LGPD and GDPR establish legal obligations dependent on facts such as controller/processor roles, purposes, jurisdiction, data subjects, lawful basis, transfers, rights, retention, breach context and regulator guidance. Technical controls support compliance evidence but do not establish legal conformity. In Brazil, consult the current consolidated law and ANPD rules; in the EU, consult the applicable GDPR text and supervisory guidance. A technical agent can flag jurisdictional uncertainty for legal/privacy owners rather than make legal conclusions (`ASR-DATA-003`).

## Sources checked 2026-12-14

| Source | Version/date and scope | License / use |
| --- | --- | --- |
| [LGPD, Law 13.709/2018, consolidated text](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709compilado.htm) | Brazil; official consolidated legislation, consulted 2026-12-14 | Statutory text; cited, not reproduced |
| [GDPR, Regulation (EU) 2016/679](https://eur-lex.europa.eu/legal-content/ENG/ALL/?uri=celex%3A32016R0679) | EU regulation; official EUR-Lex text, consulted 2026-12-14 | Statutory text; cited, not reproduced |
| [OWASP ASVS](https://asvs.owasp.org/) | v5.0.0 stable; verification controls | OWASP project license; linked |
| [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/) | Rolling; Logging, Database, Cryptographic Storage and Multi-Tenant topics | CC BY-SA 4.0; linked and paraphrased |
