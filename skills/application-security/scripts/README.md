# Application-security CLI

The `appsec` package runs on Python 3.11+ using the standard library only. From the skill directory:

```bash
PYTHONPATH=scripts python -m appsec --help
```

Each analysis command writes one structured JSON object to stdout. It makes no network requests and does not change analyzed files. `--help` is ordinary CLI help. Invalid arguments and input failures produce sanitized structured output.

## Commands

| Command | Supported input / result | Important limit |
| --- | --- | --- |
| `requirements validate [--input FILE]` | Bundled `appsec.requirements/v1`; unique IDs, record shape and source paths | Does not decide if a requirement applies or if its source interpretation is correct. |
| `threats validate --input FILE [--render]` | `appsec.threat-model/v1`; structural references, boundary crossings, declared coverage; Mermaid and traceability artifacts | An internally consistent model is not proof of threat discovery/completeness. |
| `authorization analyze --input FILE [--no-generate-cases]` | `appsec.authorization-policy/v1`; inheritance cycles, broad/conflicting grants, declared decision oracles and cross-tenant access candidates | Only exact/wildcard action/resource matching, four tenant scopes and declared role inheritance; no runtime enforcement or revocation proof. |
| `cookies check --input FILE` | `appsec.cookie-policy/v1`; context-aware declared cookie attributes | Does not inspect effective `Set-Cookie`, browser compatibility, CSRF or server-side session behavior. |
| `headers check --input FILE` | `appsec.security-headers/v1`; profile-based declared header review | Does not observe deployed response headers or prove CSP/CORS semantics. |
| `csp check --input FILE` | `appsec.csp-config/v1`; limited directive/source heuristics | Not a browser CSP implementation; nonce/hash values are not emitted; CSP does not replace XSS prevention. |
| `jwt inspect --input FILE` | One compact JWS/JWT text token or five-part JWE structure, at most 1 MiB | Decodes structure only. It does not verify signature, issuer, audience, algorithm policy, revocation or authorization; claims/bytes are omitted. |
| `crypto validate --input FILE` | `appsec.crypto-config/v1`; limited legacy-algorithm, integrity, randomness and key-lifecycle metadata checks | No implementation validation, cryptographic proof or universal parameter selection. |
| `secrets scan --path PATH` | UTF-8 text files up to 2 MiB each, 128 MiB total, 20,000 files; fixed local heuristics | No network verification, history guarantee or proof from scanner silence; raw values/snippets are never emitted. Skips common vendor/build directories. |
| `dependencies inspect --input FILE` | npm package-lock/shrinkwrap v2/v3 or simple `requirements.txt` exact pins | Inventory only; does not resolve, scan advisories, prove reachability, inspect build scripts or validate provenance. |
| `sarif normalize --input FILE` | SARIF 2.1.0, up to 10,000 results per run | Original messages/properties omitted; every result is unverified heuristic evidence. |
| `asvs coverage --input FILE` | Selected ASVS 5.0.0 controls, checked against the bundled official ID/level index, plus declared applicability, status and evidence scope/freshness | Selected control levels cannot exceed the declared level. Only the explicitly declared denominator is assessed; the index proves an ID and level exist, not applicability or implementation. |
| `findings validate --input FILE` | One `appsec.finding/v1` record or array | Valid structure does not establish the finding is true. |
| `gate evaluate --input FILE` | `appsec.assessment/v1`, local gate policy and linked `appsec.exception/v1`; baseline IDs, required checks and local evidence artifacts with SHA-256 | Resolves artifact paths relative to the assessment file directory and checks file presence, digest, declared scope and time bounds. It does not inspect artifact meaning, authenticate the producer, establish a complete baseline or prove approver authority. |
| `exceptions check --input FILE` | One exception or an array; schema and dates | Gate additionally binds exact assessment, target and affected IDs; authority/effectiveness remain externally evidenced. |
| `audit compare --before FILE --after FILE` | Two normalized assessments with same target | Removal is not proof of remediation; compare evidence and scope separately. |
| `risks assess --input FILE` | Threat model residual-risk review dates and records | No invented numeric risk score or risk-acceptance decision. |
| `catalog search --catalog NAME --query TEXT` | Local vulnerability, pattern or tool catalog | No upstream/network search. |

## Gate states and process status

`gate evaluate` returns `PASS`, `FAIL`, `INCOMPLETE` or `EXCEPTION`, with distinct exit codes 0, 1, 2 and 3 respectively. A tool/internal error uses 4. Every applicable versioned baseline item must link to one or more declared check IDs, and every declared check must link back to an applicable baseline item. Evidence records require an in-scope observed time, `max_age_seconds`, an explicit `valid_until`, a validity basis, a local file path relative to the assessment file and a SHA-256 digest that matches the file. The validity interval must fit within the per-record maximum age and remain valid at assessment and execution time. Evidence and assessment timestamps more than five minutes in the future are rejected; evidence past its declared expiry is INCOMPLETE. The file is capped at 5 MiB and cannot resolve outside that directory. Report references are positional and omit user-provided identifiers to prevent token-like values from appearing in output. A valid exception preserves and reports the underlying blocker; it does not mark it verified or grant technical approval. Invalid input and missing essential evidence are `INCOMPLETE`, not `PASS`. PASS applies only to the selected baseline and declared artifacts; the tool cannot decide whether the baseline is exhaustive, whether evidence contents prove their claims, or whether the target revision describes a deployed release.

Other analyzers use the same status vocabulary for their bounded local check. `PASS` means only that the implemented deterministic checks found no declared violation in that input; `INCOMPLETE` means context, evidence or semantic coverage is missing; heuristic candidates are never silently confirmed.

## Bundled schema validator

The CLI contains a small deterministic validator for the JSON Schema subset used by bundled schemas: local/external file `$ref`, `type`, `const`, `enum`, `required`, `properties`, `additionalProperties`, string patterns/length/formats, numeric bounds, array length/uniqueness, `allOf`, and simple `if/then`. It is not a general Draft 2020-12 implementation. Use a full compliant JSON Schema validator in integrations that require complete standard coverage; pin that validator and its schema dialect.

Input is capped at 5 MiB for JSON models and SARIF (20 MiB for dependency inventory; 2 MiB per text file in local secret scans; token 1 MiB). Duplicate JSON object keys are rejected. Diagnostic text omits arbitrary input values; authorization-model identifiers and explicit synthetic assessment identifiers may appear in results. Internal tool errors use process exit code 4.
