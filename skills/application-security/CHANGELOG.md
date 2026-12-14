# Changelog

## 1.0.0 — 2026-12-14

- Add independent progressive-loading application-security skill and shared contracts.
- Define 15 invariants and a canonical registry of normative requirements with stable IDs and evidence/exceptions.
- Add threat-model, finding, assessment, exception, policy, configuration and ASVS coverage schemas.
- Make the gate require a versioned applicability baseline, linked checks, local evidence artifacts with checked SHA-256, exact scope and time bounds; document that PASS does not prove baseline completeness or artifact truth.
- Pin an ID/level-only ASVS 5.0.0 index; reject unknown controls and selected controls above the declared level while preserving partial-denominator limitations.
- Keep gate diagnostics from echoing secret-shaped identifiers or undeclared JSON property names.
- Model explicit tenant partitions inside shared zones and prevent ambiguous coverage from being treated as complete.
- Add offline CLI for threat models, authorization policy, browser config, JWT structure, cryptographic metadata, secret candidates, dependency inventory, SARIF normalization, requirements, ASVS coverage, findings, gates, exceptions, audit comparisons and residual risk.
- Add module references, vulnerability/pattern/tool catalogs, templates, synthetic labs and agent evaluations.
- Add a gate-state lab that refreshes only synthetic timestamps in memory so PASS/FAIL/INCOMPLETE demonstrations remain reproducible after static evidence snapshots expire.
- Record official reference versions/status checked 2026-12-14.
