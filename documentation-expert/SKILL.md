---
name: documentation-expert
description: >-
  Manually audit, investigate, create, update, organize, verify, and maintain
  technical project documentation, including documentation coverage, change
  impact, generated references, and GitHub-ready READMEs. Use only when explicitly
  invoked or when a documentation objective is clearly authorized; technical
  decision records are the only passive module while this skill is active.
metadata:
  short-description: Audit, create, organize, and maintain project documentation
---

# Documentation expert

This skill is manual. A code change alone does not activate it. The repository's
`agents/openai.yaml` disables implicit invocation; preserve that policy. When
this skill is explicitly active, `decisions` is its only passive module. Every
other module requires an explicit selection or a clearly authorized
documentation objective. Do not treat an ordinary implementation task as
authorization to expand into documentation work.

## Select a module

| Module | Use for | Read |
| --- | --- | --- |
| `audit` | Compare relevant documentation with implementation and report or repair divergence as requested. | [audit](references/modules/audit.md), [evidence](references/evidence-and-source-of-truth.md) |
| `update` | Bring an existing document to the verified final state. | [update](references/modules/update.md), [lifecycle](references/documentation-lifecycle.md) |
| `create` | Produce a new technical or user-facing document. | [create](references/modules/create.md), the matching [document type](references/document-types/) |
| `organize` | Improve an existing documentation information architecture and repair navigation. | [organize](references/modules/organize.md), [information architecture](references/information-architecture.md) |
| `readme` | Create or improve the GitHub-facing project README. | [README](references/modules/readme.md) |
| `decisions` | Passively record a material technical decision while this skill is explicitly active. | [decisions](references/modules/decisions.md), [decision records](references/document-types/decisions-and-plans.md) |
| `coverage` | Assess whether important documentable surfaces have useful, discoverable documentation. | [coverage](references/modules/coverage.md), [coverage model](references/documentation-coverage.md) |
| `impact` | Identify documents affected by code, contract, schema, configuration, or infrastructure changes. | [impact](references/modules/impact.md), [drift and impact](references/documentation-drift.md) |
| `verify` | Validate links, paths, examples, contracts, references, and factual claims. | [verify](references/modules/verify.md), [executable documentation](references/executable-documentation.md) |
| `generate` | Generate or refresh documentation from structured, authoritative inputs. | [generate](references/modules/generate.md), [generated documentation](references/generated-documentation.md) |
| `review` | Independently review technical and editorial quality against sources of truth. | [review](references/modules/review.md), [independent review](references/orchestration/independent-review.md) |

Modules can be combined when the requested outcome requires it. Keep the work
proportional: a narrow change may need only an impact check or one corrected
reference. Do not expand an audit into edits unless authorized, or a small edit
into a repository-wide redesign.

## Shared operating principles

- Start with repository instructions, current documentation conventions,
  audience, consumers, and ownership. Inventory only the scope needed to answer
  the request; widen it when evidence shows cross-domain dependencies.
- Establish canonical sources before drafting. Inspect implementation, schemas,
  tests, configuration, accepted decisions, and history as relevant. A detailed
  document is not proof, and recent code is not proof of intended behavior.
- Keep implemented behavior, tested behavior, documented guarantees, intended
  architecture, observed behavior, hypotheses, and historical information
  distinguishable. Record conflicts and uncertainty instead of choosing a
  convenient source silently.
- Prefer one canonical explanation and links to repeated excerpts. Keep generated
  artifacts separate from their editable source. Do not create a universal
  directory layout, document every internal detail, or make every file an agent
  instruction.
- Write for the actual task and reader. State boundaries, prerequisites,
  contracts, non-goals, failure behavior, security implications, and verification
  where they change a reader's decision or safe use.
- Use the local tools only within their documented formats and limits. Heuristic
  matches are leads for review, never semantic proof. Do not run examples that
  can mutate data, contact external services, incur cost, or affect production.
- Preserve existing useful structure and history. Resolve one canonical owner
  for each current claim and label historical material clearly.

## Investigation, delegation, and review

Investigate directly for small, bounded, low-risk work. Delegate only when the
available agent runtime supports it and the expected gain exceeds coordination
and compute cost. Consider document count, repository size, independent domains,
evidence volume, investigation complexity, context limits, edit overlap, and the
value of independent review. Never create agents for a trivial task. If no agent
runtime is available, use the same evidence and review process yourself.

For delegated work, give each agent a bounded task contract, authorized sources,
allowed operations, output format, completion criteria, editing boundary, and
evidence requirements. Parallelize independent investigation before parallel
editing. The coordinator consolidates evidence, resolves conflicts, coordinates
ownership, checks for code changes during investigation, and validates the
integrated result. Subagent output is evidence to inspect, not authority.

For extensive, high-impact, security-sensitive, payment-related, migration, or
otherwise complex documentation, consider an independent reviewer with direct
access to the sources of truth. Avoid repeated review loops. Read the relevant
orchestration references before delegating.

## Load focused references

- Source authority, evidence mapping, conflicts, and Git history:
  [evidence and source of truth](references/evidence-and-source-of-truth.md).
- Content models, taxonomies, canonical pages, ownership, and navigation:
  [information architecture](references/information-architecture.md).
- Clear prose, terminology, Markdown, accessibility, and localization:
  [technical writing](references/technical-writing.md).
- Documentation for agents and retrieval without context flooding:
  [agent-oriented documentation](references/agent-oriented-documentation.md).
- Review, ownership, versioning, generated content, and retirement:
  [documentation lifecycle](references/documentation-lifecycle.md).
- Delegation contracts and evidence consolidation:
  [orchestration](references/orchestration/delegation.md).
- Tool inputs, outputs, examples, supported formats, and limitations:
  [local tool guide](scripts/README.md).
- Cross-module completion checks: [verification gate](references/verification-gate.md).
- Searchable [patterns](assets/patterns/catalog.md) and
  [antipatterns](assets/antipatterns/catalog.md).
- Reusable [templates](assets/templates/) and adversarial
  [evaluations](evaluations/README.md).
- Research provenance and license notes: [SOURCES.md](SOURCES.md).

## Completion

Verify the deliverable against the authorized objective. Check changed factual
claims against evidence; validate links, anchors, paths, commands, examples,
contracts, generated sources, terminology, and navigation that the work touches.
For investigations, label confirmed findings, heuristics, uncertainty,
recommendations, and non-findings separately. Do not invent completeness,
execution, test results, external-link reachability, or runtime guarantees.
Report the changes, evidence and checks actually used, material gaps, and
limitations. Do not reduce documentation quality to one arbitrary score.
