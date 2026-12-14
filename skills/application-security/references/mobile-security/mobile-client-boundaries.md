# Mobile application security boundaries

Mobile binaries and clients run under user/device control. Treat locally stored state, deep links, exported components, push payloads, backup/restore, screenshots, clipboard, logs, app extensions, WebViews, inter-process communication and device-integrity signals as distinct trust boundaries. The server remains authoritative for protected operations and tenant/resource ownership.

Apply OWASP MASVS v2.1.0 control groups and the matching MASTG tests to the actual platform, build flavor and threat model. MASVS is a verification basis, not proof that the whole product is secure. Identify which claims require device/OS/version, jailbreak/root, backup, app-store signing, hardware-backed key or platform configuration evidence. Platform attestation is a signal with privacy, availability and bypass trade-offs, not a replacement for backend authorization.

## Client-specific review points

- Keep private API credentials and server-side authority out of shipped binaries, resources, maps, assets and configuration. Obfuscation and embedded encryption do not make a client secret.
- Store local authentication material only under an appropriate OS-protected storage boundary; separate device-bound keys, exported/backup data and app-container files. Define what is wiped on logout, account removal, device loss and restore.
- Use platform cryptographic APIs and evaluate hardware-backed options against recoverability, migration and supported devices. Do not infer secure hardware from a generic “keystore” API name.
- Validate deep links/universal links/app links against exact schemes, hosts, paths, state, nonce and initiating transaction. Prevent account-linking, OAuth redirect, intent and cross-app confused-deputy flows.
- Restrict exported Android components, intent filters, content providers, URL schemes and IPC permissions. On Apple platforms, review URL handlers, entitlements, app groups, keychain access groups, extensions and universal links.
- Treat WebViews and embedded browsers as separate browser security boundaries. Restrict navigation, JavaScript bridges, file access, origin trust and mixed content; isolate third-party content.
- Consider screenshots, task-switcher previews, clipboard, notifications, autofill, accessibility services, logs and crash reports for sensitive data exposure.
- Review platform transport policy, certificate validation, pinning decisions, backup/debuggable flags, signing provenance, update path and third-party SDK data collection against supported OS versions and operations.
- Test server-side object/function/property authorization from a modified client request; never treat a hidden screen, device identifier or unpredictable object ID as permission.

## Requirement

### ASR-MOBILE-001 — Treat mobile client state and inputs as caller-controlled

- **Description:** A mobile client MUST NOT be the sole authority for authentication, authorization, resource ownership or business invariants, and MUST protect locally persisted authenticators and sensitive data according to the declared device, backup and recovery threat model.
- **Justification:** Users and malware can inspect or modify client state, replay requests, invoke exported components and restore data outside the original application flow.
- **Threat model:** Client tampering, credential extraction, intent/deep-link hijack, WebView bridge abuse, insecure backup, local disclosure, modified API request and supply-chain compromise.
- **Scope:** Android/iOS applications, extensions, SDKs, embedded web content, local storage, transport, app links and client-server protocols.
- **Verification:** Inspect signed release artifacts and effective platform manifests/entitlements; test storage/backup/logout behavior; invoke exported/deep-link paths from an untrusted app; replay altered requests against a local authorized test backend; map controls to the selected MASVS/MASTG version.
- **Evidence:** Build signature/digest; manifest and entitlement review; platform/OS matrix; sanitized device test output; backend authorization result; storage/backup lifecycle evidence; MASVS coverage and limitations.
- **Normative references:** OWASP MASVS v2.1.0 and MASTG matching release; OWASP ASVS 5.0.0 for backend APIs; NIST SP 800-63-4 where its assurance scope applies; platform official security documentation.
- **Exception:** Platform-specific controls MAY vary by supported OS and distribution channel when the exact scope, user impact, compensating control, owner and review date are recorded. Client-side-only authorization or embedded production credentials are not exceptable.

## Sources checked 2026-12-14

See [`../../SOURCES.md`](../../SOURCES.md): OWASP MASVS 2.1.0, MASTG versioned test cases, ASVS 5.0.0, platform official documentation and FIDO/WebAuthn specifications. This document paraphrases original controls and does not reproduce the standards.
