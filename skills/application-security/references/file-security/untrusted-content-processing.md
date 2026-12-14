# Files and untrusted content

Treat every upload, attachment, imported archive, remote object, generated document and third-party file as hostile bytes until processing has safely established properties required by a specific use. An extension, filename, client MIME header, magic-byte match, antivirus verdict or successful parse is not sufficient by itself. Different controls answer different questions: type identification, exploit detection, structural validation, sanitization, malware detection and business acceptance are not interchangeable.

Apply `INV-02` least privilege, `INV-03` complete mediation, `INV-09` explicit trust boundaries, `INV-10` tenant isolation, `INV-13` data minimization and `INV-14` evidence-based verification.

## Processing boundary

1. Authenticate and authorize upload initiation, destination tenant, purpose and later download. Generate server-side object identifiers; never use an unchecked client path as a storage path.
2. Bound the number of files, raw bytes, decompressed bytes, archive entries, recursion depth, image dimensions/pixels, document pages, processing time, memory, CPU, temporary disk and concurrent jobs. Apply limits before expensive parsing and at downstream converters too.
3. Validate expected format at multiple layers: allowlist intended formats; inspect signatures; parse in a maintained library; reject malformed/polyglot content when relevant; normalize or re-encode only when it preserves the intended semantics. Do not assume parser acceptance means content is safe to render or serve.
4. Store uploads outside executable/static web roots, with private-by-default ACLs and tenant scoping. Separate quarantine from approved objects. Use random server names; retain original display names only as untrusted metadata and encode them on output.
5. Extract archives into a fresh restricted destination after canonical path resolution. Reject absolute paths, traversal segments, symlink escapes, device entries, duplicate/conflicting names and resource-limit violations. Do not follow links outside the extraction root.
6. Run risky parsers/converters/scanners in a constrained process or isolated worker with no unnecessary credentials/network access. Revoke temporary access, clean temporary files, and make failure explicit. Scanner unavailability MUST NOT silently convert a quarantine decision into approval (`ASR-FILE-003`).
7. Serve files through an authorized download path with safe content disposition and content type, cache policy, range/stream limits and `X-Content-Type-Options: nosniff` where applicable. Use short-lived signed URLs only with scoped object, operation and expiry; understand URL leakage and revocation limits.

## Requirements

### ASR-FILE-003 — Untrusted files are processed under explicit format and resource bounds

- **Description:** A file-processing path MUST enforce server-side size, count, parser and expansion limits and MUST validate content using controls appropriate to the intended format and effect. Client-supplied extension and MIME values alone MUST NOT determine trust or execution/rendering behavior.
- **Justification:** Decompression bombs, parser exploits, polyglots and oversized content can bypass superficial checks or exhaust service resources.
- **Threat model:** Malicious upload, parser RCE, path traversal, archive bomb, resource exhaustion, cross-tenant object substitution.
- **Scope:** Upload, import, archive extraction, document/image/media processing, preview generation, OCR, download and external object-store ingestion.
- **Verification:** Use synthetic malformed and boundary fixtures; assert rejection before unbounded work; test MIME mismatch, path escapes, nested archive quotas and tenant substitution. Do not use real malware or public targets in routine tests.
- **Evidence:** Format/limit policy, fixture hashes and test outputs, worker isolation settings, storage ACLs and excluded parsers/providers.
- **Normative references:** OWASP ASVS 5.0.0; OWASP File Upload Cheat Sheet; CWE-22, CWE-409, CWE-434.
- **Exception:** A format not inspectable by current tooling MUST remain quarantined or receive a documented restricted processing path with an owner and residual risk (`ASR-FILE-003`). Scanner outage is not automatic approval.

### ASR-FILE-002 — File identity and retrieval authority are independent of filenames

- **Description:** The application MUST map opaque server-managed object identity to authorized owner/tenant and operation on every store, transform, export and retrieval path. Untrusted names or signed URLs MUST NOT become durable authorization.
- **Justification:** Path traversal, predictable ownership assumptions and long-lived bearer URLs can expose objects across users or tenants.
- **Threat model:** IDOR/BOLA, path traversal, cache leakage, signed-URL replay, public object-storage misconfiguration.
- **Scope:** Local filesystems, object storage, temporary files, CDN/origin delivery, multipart uploads and background conversions.
- **Verification:** Attempt path traversal and object substitution across synthetic tenants; inspect effective bucket/object ACLs; test URL scope, expiry and cache behavior; verify cleanup and revocation expectations.
- **Evidence:** Authorization decision, object key mapping, ACL/policy snapshot, tests and limits on provider-side visibility.
- **Normative references:** OWASP ASVS 5.0.0; OWASP API Security Top 10 2023 API1; CWE-22 and CWE-639.
- **Exception:** Public file access is valid only when publication is an explicit product state with owner consent or policy, declared lifecycle and cache/derivative handling; public-by-default storage is not an exception.

## Sources checked 2026-12-14

| Source | Version/date and scope | License / use |
| --- | --- | --- |
| [OWASP File Upload Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html) | Rolling guidance, consulted 2026-12-14 | CC BY-SA 4.0; summarized |
| [OWASP ASVS](https://asvs.owasp.org/) | v5.0.0 stable; verification controls | OWASP project license; linked |
| [OWASP WSTG 4.2](https://wstg.owasp.org/v4.2/) | Stable security testing guide | CC BY-SA 4.0; linked |
| [MITRE CWE](https://cwe.mitre.org/) | Weakness catalog; IDs are stable only with catalog release context | MITRE publication; cited |
