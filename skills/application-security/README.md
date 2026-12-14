# Application Security Engineering

An independent, agent- and stack-agnostic engineering skill for secure architecture, threat modeling, implementation, verification, incident handling and remediation. See [`SKILL.md`](SKILL.md) for the progressive-loading entry point and normative workflow.

## Contents

- `assets/requirements/requirements.json`: canonical normative requirement registry (`ASR-*` IDs), with rationale, threats, scope, verification, evidence, sources, exception conditions and module source paths.
- `assets/invariants/invariants.json`: fifteen cross-cutting security invariants.
- `assets/schemas/`: versioned threat model, findings, assessments, exceptions, authorization policy, config and ASVS coverage contracts.
- `references/`: module guidance and applicable sources.
- `assets/vulnerability-catalog/catalog.json`: CWE-rooted technical entries, safe/unsafe patterns and test limitations.
- `assets/patterns/catalog.json`: searchable patterns and antipatterns.
- `assets/tool-catalog/catalog.json`: mature external tools and safe integration notes.
- `examples/`, `labs/`, `experiments/`: synthetic, local fixtures and reproducible demonstrations.
- `evaluations/`: agent assessment cases and scoring rubrics, including adversarial instruction/data separation.
- `scripts/appsec/`: local standard-library Python CLI; [commands and limits](scripts/README.md).
- `tests/`: deterministic local tests for schemas, tools, gate transitions and sanitization.
- `SOURCES.md`: official source versions, status, dates, scope and reuse/licensing notes.

No scanner or active target test is run by the skill itself. It does not claim legal compliance, comprehensive source analysis, or security from the absence of findings.
