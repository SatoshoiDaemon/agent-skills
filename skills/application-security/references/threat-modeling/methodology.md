# Threat modeling method

## Purpose and boundaries

Threat modeling is a repeatable way to expose security assumptions and decision gaps before and during implementation. It is not a compliance certificate, a penetration test, or proof that every attack has been discovered. Keep the model scoped to a named system revision and review it when trust boundaries, identities, entry points, data classes, dependencies, privileged operations, or business invariants change.

Use the normalized interchange format in [`../../assets/schemas/threat-model.schema.json`](../../assets/schemas/threat-model.schema.json). The identifier is `appsec.threat-model/v1`; IDs are stable within a model and references must resolve. Do not use real credentials, personal data, or exploit material as model examples.

## Modeling sequence

1. **Set scope.** Record system purpose, revision, owner, what is in/out of scope, assumptions, and excluded deployment facts. Name the environment and actors the model does not cover.
2. **Inventory assets and security objectives.** Include data, identities, credentials, authorization state, signing/encryption keys, business value, availability, integrity, auditability, and tenant boundaries. Record asset owners and sensitivity.
3. **Map components and entry points.** Include clients, APIs, workers, databases, queues, object storage, identity providers, administrators, CI/build systems that affect the deployed application, and relevant external services. An “external” box is still a component with an owner and protocol.
4. **Draw data flows.** Identify source, destination, identity, protocol, data classes, operation, privilege, and replay sensitivity. Include asynchronous events, callbacks, exports, backups, support tooling, and administrative paths where in scope.
5. **Mark trust boundaries.** A boundary exists wherever the system changes who controls input, identity, code, policy, data, or execution. Examples include browser-to-server, tenant-to-tenant, service-to-service, operator-to-production, and application-to-provider. Record the actual enforcement point and assumptions; do not draw a boundary merely because two services have different names. Tenant partitions are an explicit logical boundary type: they can exist within one process or trust zone, and name both partition semantics (such as authenticated principal tenant versus resource tenant) and the effective enforcement point.
6. **Enumerate actors and abuse cases.** Consider unauthenticated users, ordinary users, compromised accounts, malicious tenants, insiders with narrow privileges, compromised dependencies/workloads, providers, and automated abuse. Capabilities must follow the declared threat model, not stereotypes.
7. **Analyze threats.** Apply STRIDE to components and flows, then write concrete attack/abuse scenarios. Link each threat to an asset or flow, explicit control disposition, controls, and residual risks. An empty threat list is a claim that needs evidence, not a safe default.
8. **Prioritize.** Use a stated impact/likelihood method and organizational context. Consider reachability, preconditions, blast radius, tenant count, reversibility, detection delay, and business consequences. Record uncertainty; do not compute false precision from a universal score.
9. **Select controls and evidence.** Link requirements, prevention, detection, response, owner, verification method, and evidence. Distinguish implemented from verified. A requirement is not satisfied merely because a control is planned or a scanner is clean.
10. **Review residual risk.** State what remains, who owns it, what compensates, when it expires or is reviewed, and what event triggers an earlier review. A model-level accepted threat is not automatically an approved security exception under the release gate.

## STRIDE, trees, and cases

Use the six STRIDE categories against relevant components and flows:

| Category | Security question | Typical root cause to examine |
| --- | --- | --- |
| Spoofing | Can an actor impersonate a user, service, device, or issuer? | Weak identity binding, credential replay, incomplete issuer/audience checks |
| Tampering | Can untrusted input alter data, policy, code, or an event? | Missing integrity checks, unsafe parsing, mass assignment, mutable build artifact |
| Repudiation | Can a consequential action not be attributed or reconstructed? | Missing trusted audit event, mutable logs, weak correlation or identity evidence |
| Information disclosure | Can a principal learn protected data or secrets? | Broken object/property authorization, cross-tenant cache, excessive response/logging |
| Denial of service | Can bounded resources be consumed or a critical workflow blocked? | Unbounded work, expensive query, queue starvation, retry storm |
| Elevation of privilege | Can an actor gain authority beyond the intended role or scope? | Confused deputy, policy composition error, stale grant, unsafe admin path |

STRIDE is a prompt for analysis, not a complete threat catalog. Add domain-specific scenarios for authorization, business logic, abuse, cryptography, supply chain, privacy, and partial failure.

Use an attack tree to make a goal and alternative/conjunctive preconditions explicit. Use an abuse case for an actor exploiting a supported feature (for example, repeated redemption across concurrent requests). Use a misuse case to describe a forbidden interaction and its expected safe result. Do not treat tree depth or number of nodes as risk.

## Completeness and confidence

The local validator checks required structures, cross-references, trust-boundary declarations, declared coverage, and some unresolved items. It can detect a flow with endpoints in different trust zones that omits its modeled boundary. It cannot infer assets, identities, flows, business rules, actual deployment topology, or attacker capability from an empty diagram.

All nine coverage dimensions in `coverage` must have a status, rationale, and evidence references: assets, entry points, identities, data flows, trust boundaries, tenant isolation, threat analysis, controls, and residual risks. `metadata.tenant_model` is explicitly `single`, `multi`, or `unknown`; for a multi-tenant system every flow states its tenant scope, and tenant-scoped flows reference a tenant-partition boundary. Mark `unknown` or `incomplete` when facts are missing. `not_applicable` needs a reason and conflicts with a declared multi-tenant model. Marking every dimension `complete` yields only `declared_complete_unverified`; the tool always warns that discovery completeness is unproven.

Model uncertainty explicitly. Separate:

- Observed facts from owner-provided claims and design assumptions.
- Existing controls from planned controls.
- A control's implementation from evidence that it works.
- A theoretical attack path from a demonstrated boundary violation.
- Residual risk acceptance from remediation.

Revisit the model after an incident, material architecture change, new third-party integration, authz/authn change, tenant model change, sensitive data expansion, or a control's failure. Record revision and review evidence.

## Local validation and output

The dependency-free validator accepts one JSON document and makes no network calls:

```bash
python scripts/appsec/threats.py examples/threat-model.minimal.json --render
```

For stdin, use `-`. Output is one JSON document containing `validation`, `completeness`, sanitized structural errors, declared coverage gaps, and an assurance note. With `--render`, it also includes a Mermaid DFD and a threat-to-control/risk Markdown matrix. Diagram labels are generated from model IDs; rendering is not a security test. The process exits `2` for unreadable, malformed, or structurally inconsistent input and `0` for structurally valid input, including models with coverage gaps. Consumers must inspect `coverage_gaps`; exit `0` is not PASS.

For full JSON Schema checks, validate against the v1 schema with a JSON Schema Draft 2020-12 validator in CI. The local script deliberately remains standard-library-only and checks semantic cross-references in addition to basic shape; it does not claim to be a complete JSON Schema implementation.
