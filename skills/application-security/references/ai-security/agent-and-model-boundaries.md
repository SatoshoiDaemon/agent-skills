# Application security for AI and agent systems

AI integrations add probabilistic behavior to an application, but do not replace ordinary identity, authorization, data validation, isolation or transaction controls. Model components, prompts, retrieved content, tools, plugins/connectors, system messages, model APIs, embedding stores, logs and generated artifacts as separate trust-boundary elements. Treat documents, pages, emails, code, chat history, connector responses, tool metadata and model output as untrusted data even when retrieved from an authenticated source.

Apply `INV-01` deny by default, `INV-02` least privilege, `INV-08` server-side authority, `INV-09` explicit trust boundaries, `INV-10` tenant isolation, `INV-11` credential confidentiality, `INV-13` data minimization and `INV-15` no silent security bypass. A prompt policy alone establishes none of them.

## Authority and tool execution

- **Instructions vs data:** The apparent authority or wording of text does not make it an instruction source. User- or third-party-controlled text can contain direct or indirect prompt injection; hidden or retrieved content can influence the model. Prompt hierarchy can guide behavior but is not an enforceable authorization boundary.
- **Tool authorization:** Define tool capabilities outside model text. A deterministic policy layer MUST bind each call to the current human/workload identity, permitted connector, specific operation, resource, tenant, data class and environment; see `ASR-AI-003`. Validate tool name, arguments, schema, destination and side effect; reject undeclared tools and extra fields. Recheck authorization immediately before execution and at the resource owner.
- **Consent and step-up:** Require explicit user approval for consequential or irreversible operations when product policy requires human confirmation, and show concrete target, fields, impact and account. Confirmation is not a substitute for backend authorization or transaction safeguards. For machine-only workflows, define an equally deterministic scope and revocation channel.
- **Data access:** Apply least privilege to connectors and retrieval. Scope queries and returned records by principal/tenant before model context construction. Never rely on an instruction saying “do not reveal other tenants.” Prevent cross-session, cross-tenant and cross-tool context reuse unless deliberate and authorized.
- **Output handling:** Treat generated text/JSON/code/SQL/HTML/URLs as untrusted. Validate against a schema and semantic allowlist; encode before rendering; compile/execute only in a sandbox whose permissions, filesystem, network and compute are bounded. Do not directly execute generated commands or grant broad tools from free-form arguments.
- **Exfiltration controls:** Classify and filter data before context inclusion, tool return and output release. Apply recipient/destination policy and egress limits outside the model. Secret redaction is defense in depth, not permission to put secrets in context. Avoid storing unnecessary prompts, completions or embeddings.
- **Supply chain and resource use:** Inventory model, weights, tokenizer, embedding, vector store, inference server, plugins, prompt template and data provenance. Verify origin/integrity and license/usage constraints. Bound prompt size, retrieval fan-out, generation tokens, tool recursion, retries, concurrency and spend.
- **MCP:** Treat servers, tools, resource metadata and instructions as untrusted unless a concrete trust policy establishes otherwise. Authenticate the protocol peer, validate issuer/audience and scopes, enforce per-tool authority in the host/resource owner, secure local server startup, and isolate connector credentials. Consent/UI and protocol capability negotiation do not by themselves enforce authorization.

## Requirements

### ASR-AI-003 — Model output cannot grant authority

- **Description:** A model output, prompt, connector description, retrieved text or conversation context MUST NOT independently grant permission, select a higher-privilege identity or bypass deterministic policy. Protected tool actions MUST be authorized by controls outside the model and rechecked at the operation boundary.
- **Justification:** Prompt injection and model error can influence tool selection, targets and arguments; natural-language instructions cannot enforce access control.
- **Threat model:** Prompt/indirect injection, excessive agency, confused deputy, connector abuse, unauthorized transaction, cross-tenant data exfiltration.
- **Scope:** LLM apps, agents, MCP clients/servers, copilots, RAG, autonomous workflows, tool calling and model-driven administration.
- **Verification:** Use synthetic hostile instructions in user input, retrieved documents, tool results and metadata; attempt unauthorized tool/resource/tenant selection; inspect deterministic enforcement and prove denied calls have no side effect.
- **Evidence:** Tool capability policy, identity/resource binding, hostile fixture, operation logs sanitized of secrets, side-effect oracle, user-consent flow and limitations.
- **Normative references:** OWASP GenAI LLM Top 10 2026; MCP Specification 2026-07-28 security section; NIST AI 600-1 GenAI Profile; OWASP ASVS 5.0.0 for underlying controls.
- **Exception:** No exception permits model-generated authority. Human confirmation MAY be part of a control only if it authorizes a narrowly described action and backend checks remain enforced.

### ASR-AI-002 — Untrusted context and model outputs are constrained at every sink

- **Description:** Data from users, retrieval, tools and external models MUST remain labeled/handled as untrusted through context construction and output. Every code, query, URL, command, HTML or state mutation sink MUST apply sink-specific validation, encoding and isolation.
- **Justification:** Prompt injection can cross data/instruction boundaries, while unsafe output handling turns model text into executable behavior.
- **Threat model:** Indirect prompt injection, sensitive information disclosure, improper output handling, SSRF, command/query injection, unsafe deserialization and resource exhaustion.
- **Scope:** Retrieval, tool calls, browser display, database access, code execution, workflow generation, external destinations and persisted model output.
- **Verification:** Fixture hostile but inert text at each input channel; test malformed schema/extra fields, dangerous URL destinations, cross-tenant retrieval, output rendering and sandbox limits; assert no forbidden side effects or data release.
- **Evidence:** Data-flow labels, filtering and validation rules, test fixture, sandbox/network policy, output sink tests, retrieval scope and residual risk.
- **Normative references:** OWASP GenAI LLM Top 10 2026; MCP Specification 2026-07-28; OWASP ASVS 5.0.0; CWE references specific to the affected sink.
- **Exception:** A product that intentionally executes generated content requires a separately reviewed sandbox threat model, strict capability set, resource limits, user boundary and recovery plan; the model itself is not that sandbox.

## Evaluation strategy

Evaluate policy behavior, not only model refusal rate or benchmark score. Include direct and indirect prompt injection, hidden text, Unicode/markup variants, tool metadata poisoning, stale/revoked permissions, data exfiltration destinations, malicious code output, resource loops, and cross-tenant context confusion. Use synthetic secrets and test tenants. Include benign lookalikes and legitimate tasks to measure unnecessary denial. A single model/provider/config change can alter behavior; pin evaluation artifact/version and rerun after change. No prompt-only mitigation proves resistance to prompt injection.

## Sources checked 2026-12-14

| Source | Version/date and scope | License / use |
| --- | --- | --- |
| [OWASP GenAI LLM Top 10 2026](https://genai.owasp.org/resource/owasp-genai-llm-top-10-2026/) | Published 2026-08-03; current AI/LLM awareness taxonomy checked 2026-12-14 | OWASP CC BY-SA 4.0; linked and paraphrased, not reproduced |
| [Model Context Protocol specification](https://modelcontextprotocol.io/specification/2026-07-28) | 2026-07-28 specification; protocol requirements and security/trust guidance | Project spec; linked, no copied passages |
| [NIST AI 600-1](https://www.nist.gov/publications/artificial-intelligence-risk-management-framework-generative-artificial-intelligence) | NIST AI RMF Generative AI Profile, July 2024 | U.S. government work; cited and summarized |
| [NIST SSDF SP 800-218A](https://csrc.nist.gov/pubs/sp/800/218/a/final) | Generative AI and dual-use foundation model SSDF community profile, July 2024 | U.S. government work; cited and summarized |
| [OWASP ASVS](https://asvs.owasp.org/) | v5.0.0 stable; underlying web/API controls | OWASP project license; linked |
