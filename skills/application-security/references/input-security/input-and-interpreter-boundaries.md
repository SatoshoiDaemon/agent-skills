# Input and interpreter boundaries

An input is untrusted because of its provenance and validation boundary, not because it looks unusual. Treat user, tenant, partner, browser, file, webhook, queue, model, tool, database-import, and third-party values as data until a specific parser and policy establish a narrower interpretation. Preserve source, encoding, length, structure, and canonicalization rules across proxies and application layers.

## Root-cause method

1. Name the source and trust boundary. Identify any proxy, decoder, normalizer, parser, model, or storage layer that transforms the value.
2. Name the eventual interpreter or sensitive sink: SQL/NoSQL, shell, template, LDAP, HTML/DOM, URL/fetch, filesystem, archive, regex, deserializer, or policy expression.
3. Trace the value and its structure to that sink. A validation regex at an earlier layer is not proof that a later parser sees the same value.
4. Prefer typed APIs and parameter binding that keep data separate from executable syntax. Allowlist grammar and context-specific validation constrain semantics; output encoding protects the final output context. They solve different problems.
5. Bound size, nesting, cardinality, time, memory, fan-out, recursion, and decompression before expensive parsing. Reject ambiguity and parser disagreement at the first shared boundary.
6. Test canonicalization variants, duplicate keys, invalid Unicode, multi-byte encodings, alternate separators, null bytes, nested encodings, malformed boundaries, and proxy/backend disagreement where those forms can reach the parser.

## Vulnerability families and controls

- **SQL/NoSQL/LDAP/command/template injection:** root cause is data being reinterpreted as query, command, filter, or template syntax. Use parameterized queries and structured APIs. If a feature intentionally accepts expressions, define a small grammar, resource budget and sandbox; escaping alone is not a universal defense.
- **XSS and DOM injection:** validate/encode for the exact HTML, attribute, JavaScript, CSS, URL or DOM sink. Prefer safe DOM APIs and Trusted Types where supported. CSP is defense in depth, not output encoding.
- **SSRF and unsafe redirects:** parse destinations with a strict scheme/host/port policy; resolve and revalidate addresses at connection time; constrain redirects, DNS rebinding, proxy behavior, credentials, link-local/metadata ranges and egress. Do not assume URL parsing alone prevents network access to a forbidden target.
- **Path traversal and archive extraction:** use directory handles or safe extraction APIs, normalize according to the target filesystem, reject absolute paths/links and enforce containment after canonicalization. Bound entry count, nesting, total expanded bytes and CPU.
- **Unsafe deserialization and prototype pollution:** choose non-executable formats, constrain type/field allowlists, reject dangerous key paths, enforce depth/size and version schemas. Authentication of a serialized blob does not make unsafe object construction harmless.
- **Request smuggling / parser differential:** align HTTP framing and canonicalization across client, proxy, gateway and origin; reject ambiguous/conflicting framing. Test the exact intermediary chain and protocol versions.
- **ReDoS / resource exhaustion:** avoid untrusted catastrophic regex paths; bound input and execution time, use safer parsers, and test pathological but inert payloads under resource budgets.
- **Mass assignment / property-level authorization:** bind only explicitly writable fields, then authorize each protected field and state transition on the server. A valid schema does not grant permission to mutate every field it can parse.

## Requirements

### ASR-IN-002 — Preserve data/instruction separation through parsing and sinks

- **Description:** Values crossing an untrusted-input boundary MUST be parsed under an explicit, bounded grammar and MUST remain data at executable sinks unless an explicitly reviewed interpreter, authorization rule and isolation boundary permit execution.
- **Justification:** Injection and parser differential flaws arise when one layer treats data as a different language or authority than the previous layer.
- **Threat model:** SQL/command/template/LDAP injection, XSS, SSRF, request smuggling, unsafe deserialization, path traversal, ReDoS, prompt/tool injection and resource exhaustion.
- **Scope:** All external, persisted, imported, generated or model/tool-sourced input and every parse/execute/render/query/network/filesystem sink.
- **Verification:** Trace source-to-sink paths; test metacharacters, malformed encodings, duplicate fields, canonicalization variants, oversized/nested input, and proxy/backend disagreement; verify parameterized or typed sink APIs and no forbidden side effects.
- **Evidence:** Data-flow/source map; parser and sink configuration; representative negative vectors; resource limits; sandbox/egress policy where execution is intentional; sanitized regression results and uncovered paths.
- **Normative references:** OWASP ASVS 5.0.0; OWASP WSTG 4.2; CWE-20, CWE-74, CWE-78, CWE-79, CWE-89, CWE-918; relevant protocol/parser documentation for the actual stack.
- **Exception:** An application expression feature requires an explicit grammar, purpose, principal/resource authorization, bounded execution, isolation and owner review. No exception permits untrusted code execution with ambient production authority.

## Verification limits

Static patterns can detect some dangerous APIs but generally cannot prove a tainted value reaches a sensitive sink, that encoding matches the final context, or that upstream and downstream parsers agree. Dynamic tests can miss untested routes and states. A result is scoped to the source revision, runtime/parser versions, intermediary path, test inputs and resource budget actually exercised.

## Sources checked 2026-12-14

See [`../../SOURCES.md`](../../SOURCES.md): OWASP ASVS 5.0.0, WSTG 4.2, Cheat Sheet Series (living), HTTP RFC 9110–9114, CWE 5.0 and the official interpreter/platform documentation applicable to the implementation. Content is original synthesis; external works are linked, not reproduced.
