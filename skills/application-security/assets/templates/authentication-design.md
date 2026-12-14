# Authentication design

- Human/workload identities and lifecycle:
- Assurance target and threat rationale:
- Protocol/provider and exact version:
- Supported clients / browsers / devices:

## Flows

Document enrollment, primary authentication, MFA/step-up, recovery, email verification, account linking/unlinking, logout, device recognition and deprovisioning separately.

| State | Event and proof | Preconditions | Atomic mutation | Token/session result | Denial/replay/concurrency behavior |
| --- | --- | --- | --- | --- | --- |
|  |  |  |  |  |  |

## Requirements, evidence, risks, decisions

- Password hash algorithm/library/profile and calibration evidence:
- Factor classes, phishing resistance and recovery trade-offs:
- Enumeration, stuffing, brute-force and replay controls:
- Session invalidation and credential revocation:
- OAuth/OIDC issuer, redirect, state, PKCE, nonce and audience validation:
- Service identity issuance and least privilege:
- Requirements / tests / evidence:
- Exceptions and residual risk:
