# Application security incident response

Incident response is part of application security design: the system needs enough safe, trustworthy evidence and operational access to detect, investigate, contain, recover and learn. Define roles, decision authority, escalation, out-of-hours ownership, provider contacts, evidence custody, communication channels and restoration criteria before an incident. A plan is not a control unless responders can exercise it in the deployed architecture.

Apply `INV-04` fail securely, `INV-06` defense in depth, `INV-11` credential confidentiality, `INV-14` evidence-based verification and `INV-15` no silent security bypass.

## Response lifecycle

1. **Prepare:** Maintain contact/runbook ownership, service and data inventory, identity/key/secret rotation procedures, containment actions, clean recovery sources, forensic access, legal/privacy contacts and synthetic exercise scenarios.
2. **Detect and validate:** Correlate relevant identity, policy, administrative, deployment, data export, key, runtime and abuse events. Classify reports as observed facts, hypotheses, confirmed vulnerabilities or insufficient evidence. Preserve uncertainty and source provenance.
3. **Contain:** Revoke or rotate affected credentials and sessions; disable compromised integrations; isolate affected workloads; block a narrow exploit path; preserve evidence and avoid destroying data needed to establish scope. Check for dependent identities, caches, replicas, queued actions and derived secrets.
4. **Eradicate and recover:** Patch root cause, remove persistence or compromised artifacts, rebuild from a verified source, rotate exposed keys/tokens, invalidate caches, restore clean data and validate authorization/integrity before reopening. Recovery tests need explicit success criteria and post-recovery monitoring.
5. **Communicate and learn:** Notify affected owners and required parties through authorized channels; document timelines, impact, decisions, evidence, uncertainties, residual risk, root cause and corrective actions. Feed findings to threat models, regression tests, secret lifecycle, dependency process and architecture.

## Evidence handling

Keep timestamps with time-source uncertainty, artifact/source hashes, tool versions, commands/queries, actor and scope. Preserve original evidence and produce redacted copies for broader access. Do not place credentials or unnecessary personal data in tickets or reports. Limit evidence access and retention. Chain of custody and legal hold needs depend on organizational and jurisdictional requirements; involve incident response and counsel.

## Requirements

### ASR-IR-004 — Security events enable investigation without credential leakage

- **Description:** Security-sensitive workflows MUST emit enough protected, structured evidence to identify actor/workload, action, target class, decision, time, outcome and correlation without recording credential values or unnecessary sensitive payloads.
- **Justification:** Missing or unsafe telemetry prevents containment and can create a second credential-exposure incident.
- **Threat model:** Detection evasion, credential theft via logs, repudiation, overcollection, incomplete incident scope.
- **Scope:** Authentication and recovery, authorization, tenant boundary, secret/key changes, privileged operations, data access/export/deletion, release and security policy changes.
- **Verification:** Inject synthetic secret canaries; test redaction through application, queue, exception, tracing and sink pipelines; verify event access controls, integrity and delivery under failure.
- **Evidence:** Event contract, test results, sink policy/retention, access review and documented blind spots; sanitize any logs before attachment (`ASR-IR-004`).
- **Normative references:** OWASP ASVS 5.0.0; NIST CSF 2.0; NIST SSDF SP 800-218.
- **Exception:** A known visibility gap requires accountable owner, compensating signal, residual risk and review date. Credential values are never accepted as a logged field.

### ASR-IR-002 — High-impact security incidents have an exercised containment and recovery path

- **Description:** Systems whose compromise can expose sensitive data, credentials, tenant boundaries or critical operations SHOULD have an owner-approved, tested path to contain affected authority and restore from verified state. Recovery MUST NOT rely on reusing credentials or artifacts known to be compromised.
- **Justification:** Incident response fails when high-impact permissions and recovery dependencies are unknown or untested.
- **Threat model:** Credential compromise, tenant data exposure, malicious release, destructive access, prolonged outage, unsafe rollback.
- **Scope:** Production services and release paths with material data, identity, financial, safety or availability impact.
- **Verification:** Tabletop or isolated exercise: revoke identity; invalidate sessions/tokens; disable a connector; rotate keys; contain queued work; restore synthetic data/artifact; verify authorization and logging post-recovery.
- **Evidence:** Named owner, runbook revision, exercise date/scope/outcomes, time to contain/recover, unresolved assumptions and corrective actions.
- **Normative references:** NIST CSF 2.0; NIST SSDF SP 800-218; applicable regulator and contractual incident procedures.
- **Exception:** A recovery gap requires explicit risk owner, impact scope, compensating controls, expiry, review and remediation plan. Legal reporting deadlines are not waived by technical exceptions.

### ASR-IR-003 — Legal notification decisions remain with accountable legal/privacy owners

- **Description:** Security analysis MUST distinguish technical facts and evidence from legal conclusions about applicability, notification thresholds, recipients and deadlines. An agent MUST NOT declare legal compliance or substitute for the designated legal/privacy decision owner.
- **Justification:** Jurisdiction, controller/processor roles, data types, risk to people, contracts and current regulator rules affect notification decisions.
- **Threat model:** Misclassification or delay may compound harm, breach legal duties or mislead affected people and regulators.
- **Scope:** Incident reports, privacy/security assessments and response plans when personal data, contractual reporting or jurisdiction-specific duties may apply.
- **Verification:** Review report language for legal conclusions; confirm a named legal/privacy owner has received facts and made the determination; verify consulted law/guidance date and jurisdiction.
- **Evidence:** Sanitized factual incident timeline, affected data/subjects scope if known, source versions and access dates, named owner decision and unresolved facts.
- **Normative references:** LGPD (Law 13.709/2018); ANPD Resolution CD/ANPD No. 15/2024 and current guidance; GDPR (Regulation (EU) 2016/679) when applicable.
- **Exception:** No exception authorizes an agent to make the legal determination. If an accountable decision is unavailable, the assessment remains `INCOMPLETE` and escalates the unresolved deadline question.

## Legal/notification boundary

Notification thresholds and timing depend on current applicable law, regulator rules, contract, controller/processor roles, affected data and facts (`ASR-IR-003`). The engineering agent can prepare a factual incident summary and flag decision points. In Brazil, validate the current LGPD text and ANPD Resolution CD/ANPD No. 15/2024 and current ANPD guidance; other jurisdictions require their own current sources.

## Sources checked 2026-12-14

| Source | Version/date and scope | License / use |
| --- | --- | --- |
| [NIST Cybersecurity Framework](https://www.nist.gov/cyberframework) | v2.0, February 2024; Govern, Identify, Protect, Detect, Respond, Recover outcomes | U.S. government work; summarized |
| [NIST SSDF SP 800-218](https://csrc.nist.gov/pubs/sp/800/218/final) | v1.1; vulnerability response and lifecycle practices | U.S. government work; summarized |
| [LGPD, Law 13.709/2018](https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2018/lei/l13709compilado.htm) and [ANPD incident guidance](https://www.gov.br/anpd/pt-br/anpd/canais_atendimento/agente-de-tratamento/comunicado-de-incidente-de-seguranca-cis) | Brazil; current consolidated law and Res. CD/ANPD 15/2024 guidance consulted 2026-12-14 | Official public law/guidance; cited, not reproduced |
| [GDPR, Regulation (EU) 2016/679](https://eur-lex.europa.eu/legal-content/ENG/ALL/?uri=celex%3A32016R0679) | EU text; assess jurisdiction and facts with legal/privacy owners | Statutory text; cited, not reproduced |
