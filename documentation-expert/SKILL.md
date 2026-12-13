---
name: documentation-expert
description: Manually audit, update, create, organize, and improve project documentation, including GitHub-ready READMEs; only technical-decision records are passive while this skill is explicitly active.
metadata:
  short-description: Audit, create, organize, and maintain project documentation
---

# Documentation expert

This is a manual skill. Invoke it explicitly with one or more modules:

- `audit`: compare current documentation with current code and report or repair divergence as requested;
- `update`: update existing documentation to describe the final current system;
- `create`: create new technical or user-facing documentation;
- `organize`: organize existing documentation into a clear folder structure and repair its references;
- `readme`: create or improve a GitHub-ready project README;
- `decisions`: the only passive module—while this skill is active, record significant technical decisions as the project advances.

The skill itself must not activate automatically. A task that merely edits code does not invoke it unless the user requests documentation work or explicitly activates the skill. Once active, the `decisions` module may act passively; all other modules require explicit selection or a clearly stated documentation objective.

## Evidence and source of truth

Before reading or writing documentation:

1. read repository-local instructions and documentation conventions;
2. inventory current documentation, READMEs, architecture notes, ADRs, API specs, runbooks, generated docs, examples, and links;
3. inspect relevant code, schema, migrations, configuration, routes, workers, tests, scripts, and package commands;
4. identify the audience, real consumers, public contracts, and expected maintenance owner;
5. inspect Git history when implementation intent or historical documentation is ambiguous.

Treat executable behavior, validated contracts, schema, tests, and current configuration as evidence. Do not assume documentation is correct because it is detailed, and do not assume code is correct because it is current. Flag conflicts and distinguish:

- current implemented behavior;
- intended but unimplemented behavior;
- historical behavior;
- recommendations or future work;
- unresolved facts.

Preserve the repository's existing structure and visual conventions where they are intentional. Prefer updating a relevant document over creating a duplicate. Do not expand documentation work into unrelated cleanup.

## `audit` module

Compare documents with the current implementation and classify each relevant finding:

- `CURRENT`: documentation matches verified behavior;
- `STALE`: describes a route, model, command, configuration, workflow, or capability that no longer exists;
- `MISSING`: current behavior has no necessary documentation;
- `CONFLICTING`: code, schema, tests, and documents disagree;
- `HISTORICAL`: intentionally retained history and clearly labeled;
- `UNKNOWN`: evidence is insufficient and requires investigation.

Audit, as applicable:

- domain boundaries, ownership, architecture, and system responsibilities;
- API routes, payloads, status codes, errors, authentication, authorization, and compatibility;
- database models, migrations, RLS, persistence, retention, and invariants;
- workflows, state transitions, jobs, webhooks, retries, idempotency, and failure handling;
- configuration, environment variables, secrets, deployment, observability, backup, restore, and incident response;
- local development, test, build, release, and operational commands;
- frontend/backend responsibilities and user-visible behavior.

For every finding, cite the document and concrete code/configuration evidence. If the user requested an audit only, do not silently edit files.

## `update` module

Update existing documents to the final current state:

- preserve useful structure, terminology, links, and explicitly historical records;
- rewrite stale current-state claims instead of layering contradictory notes;
- update examples, routes, commands, configuration names, schema references, diagrams, screenshots, and links;
- document security boundaries, invariants, failure modes, prerequisites, and operational steps when they affect safe use;
- use canonical project vocabulary and link to the implementation or contract when that improves verification;
- describe what the system is now, not the editing process.

Remove or rewrite operational references to dead routes, old aliases, obsolete environment variables, removed models, and unsupported capabilities. Keep such material only in clearly labeled historical or migration documentation when it has real value. After code changes, update documentation from the final implementation—not from an intermediate plan.

## `create` module

Before creating a document, identify:

- audience: agent, developer, maintainer, operator, API consumer, security reviewer, or end user;
- task and decision the document should enable;
- authoritative sources and expected owner;
- whether an existing document should be extended;
- prerequisites, examples, failure cases, security warnings, and verification steps.

Choose the smallest useful document type:

- guide for onboarding or a repeatable workflow;
- reference for stable contracts, commands, configuration, or schemas;
- runbook for operations and recovery;
- architecture document for boundaries, relationships, and invariants;
- ADR/decision record for a significant technical choice;
- migration note or changelog for a time-bounded transition.

Write concrete current-state content. State prerequisites, inputs, outputs, failure behavior, security implications, and verification commands where relevant. Do not add generic tutorials, speculative architecture, or unsupported capabilities.

## `organize` module

Organize documentation only after inventorying files, links, consumers, generated outputs, and repository conventions. Do not move files just to reduce visual clutter.

Prefer a small, discoverable structure such as:

```text
README.md
docs/
  architecture/   system boundaries and architectural explanations
  guides/         developer and user workflows
  reference/      stable contracts, commands, configuration, schemas
  operations/     deployment, monitoring, backup, restore, incident runbooks
  decisions/      ADRs and technical decision records
  migrations/     time-bounded upgrade or migration notes
```

Adapt this structure to the project. Do not create empty categories or split a document when it remains clearer in one place. Keep one canonical home for each topic.

When moving documentation:

1. search all repository references, links, scripts, CI, package metadata, and external-facing instructions;
2. move or rename the file with a clear current name;
3. repair relative Markdown links, image paths, anchors, code references, and navigation indexes;
4. update links from READMEs and other documents;
5. distinguish generated documentation from hand-authored sources;
6. check for broken links and duplicate content;
7. preserve historical documents or redirects only when a real consumer needs them.

Do not leave duplicate copies with different claims. If a topic has multiple audiences, keep one authoritative reference and link to audience-specific explanations.

## `readme` module: GitHub-ready README

Create or improve the root `README.md` for someone discovering the repository on GitHub. Derive every claim from the actual project. A strong README generally contains, in an order appropriate to the project:

1. project name and one-sentence purpose;
2. status or maturity when known;
3. a concise feature/capability summary;
4. prerequisites and supported runtime/tool versions;
5. installation and configuration steps with safe placeholder values;
6. minimal quickstart or first successful command;
7. usage examples or API entry points;
8. architecture overview and links to deeper docs;
9. development commands, tests, formatting, lint, and typecheck;
10. deployment or operational guidance when the repository owns it;
11. security and secrets guidance;
12. documentation index and contribution guidance;
13. license and acknowledgements only when verified.

GitHub README rules:

- make the first screen understandable without reading the entire repository;
- use valid Markdown headings with a logical hierarchy;
- add badges only for real, maintained workflows and verified URLs;
- never include credentials, real tokens, private URLs, or instructions that expose secrets;
- make shell commands copyable and indicate the working directory or required environment;
- distinguish local development from production deployment;
- link to deeper documents using repository-relative paths and stable anchors;
- do not claim that tests, CI, deployment, integrations, or features exist unless verified;
- keep the README a gateway, not a duplicate of every document under `docs/`.

## Markdown and technical writing standards

Use clear, scannable Markdown:

- one `#` title per document;
- headings in a logical hierarchy without skipping levels for visual styling;
- short paragraphs with one idea each;
- numbered lists for ordered procedures and bullets for unordered facts;
- blank lines around lists, tables, blockquotes, and code fences;
- fenced code blocks with a language identifier;
- tables only for compact comparisons or mappings that are easier to scan than prose;
- admonitions or blockquotes only when the repository renderer supports them;
- descriptive link text instead of “click here”;
- alt text for meaningful images and captions/context when screenshots require interpretation;
- no raw HTML unless the repository's renderer requires it.

Technical writing should:

- name the audience and outcome early;
- use active voice and precise verbs;
- define domain terms on first use and use one term consistently afterward;
- separate requirements, guarantees, recommendations, examples, warnings, and unresolved questions;
- explain why a non-obvious step exists, especially for security, migrations, data loss, or operational order;
- show expected output only when it is stable and verified;
- keep examples minimal, runnable, and safe;
- avoid filler, marketing claims, vague adjectives, and unbounded “simply” instructions;
- prefer explicit dates, versions, paths, and commands over “currently” or “as usual”;
- avoid documenting implementation details that consumers do not need unless they affect maintenance or safety.

## Internal references and navigation

Use repository-relative links for tracked documents:

```markdown
See [the deployment runbook](docs/operations/deployment.md) and
[the API reference](docs/reference/api.md).
```

Rules for references:

- link to canonical documents, not copied excerpts;
- use paths that remain valid from the linking file's directory;
- use stable heading anchors and verify that headings produce the expected anchor;
- update inbound links when a document moves or is renamed;
- do not use local absolute filesystem paths or editor-specific URIs in repository docs;
- external links should be intentional, reachable, and labeled when they are version-specific;
- mark links to historical documents as historical;
- avoid circular navigation that prevents a reader from finding the primary reference;
- maintain an index or “documentation map” when the repository contains enough documents to need one.

## `decisions` module: the only passive part

While this skill is explicitly active, notice decisions that materially affect architecture, domain boundaries, API contracts, schema/migrations, security, integrations, operations, dependencies, or user-visible behavior. Record them without requiring a separate prompt for every decision. Do not create records for trivial naming, local refactoring, or obvious implementation details.

First search for an existing ADR, architecture document, decision log, or relevant section. Extend it when it owns the topic. If no convention exists, use a focused file under `docs/decisions/`, with a stable name such as `docs/decisions/001-provider-confirmed-payments.md`.

Each decision record should contain:

- title, status (`proposed`, `accepted`, `superseded`, or `rejected`), date, and scope;
- context/problem and constraints;
- decision and explicit non-goals;
- alternatives considered and why they were rejected;
- consequences, risks, operational impact, and follow-up conditions;
- affected domains, contracts, data, security properties, and consumers;
- links to implementation, tests, migrations, or related decisions.

Document the final decision, not every intermediate thought. If it changes, update the record and mark superseded decisions clearly. Keep the passive behavior scoped to the duration of the explicitly activated skill session.

## Verification gate

Before finishing any module, verify:

1. changed claims have evidence in code, schema, configuration, tests, or an explicitly labeled decision;
2. links, paths, commands, routes, environment names, anchors, and examples are current;
3. the document is in the repository's expected location and has one canonical owner;
4. no operational document points to a removed contract;
5. the intended audience can follow prerequisites and verify success;
6. security, data-loss, migration, and rollback implications are visible;
7. the README is accurate for a fresh GitHub reader;
8. decision records are neither missing for significant choices nor duplicated for trivial ones;
9. Markdown formatting, spelling, link checks, generated-doc checks, and relevant tests pass when available.

When documentation and implementation remain in conflict, report the exact conflict and the evidence needed to resolve it. Do not silently choose whichever version is easier to write.
