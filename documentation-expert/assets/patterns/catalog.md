# Documentation patterns catalog

Search by title or tags. Patterns are options, not rules. Apply them when their
context fits, and verify the outcome for the actual reader.

## Single source of truth

**Tags:** `canonical-source`, `duplication`, `contracts`  
**Context:** A fact or contract is repeated across pages, code, and schemas.
**Symptoms:** Values drift; readers cannot tell which page wins. **Consequences:**
incompatible consumers, stale examples, costly edits. **Alternative:** Assign one
canonical source per claim/field and link to audience-specific explanation.
**Example:** OpenAPI owns request fields; an auth guide explains token setup and
links to it. **Validate:** Identify the authority owner and compare one sample
consumer's path to the canonical claim.

## Docs as code

**Tags:** `workflow`, `version-control`, `validation`  
**Context:** Docs change with a versioned software product. **Symptoms:** Content
is reviewed separately or cannot be tied to code revisions. **Consequences:**
late drift and missing change context. **Alternative:** Use Git, code review,
issue tracking, and relevant checks where they fit; retain a CMS when it serves
the workflow better. **Example:** Contract and generated reference update in the
same PR as the endpoint. **Validate:** Confirm the review sees docs diffs and a
change trigger exists; do not require docs changes for internal refactors.

## Progressive disclosure

**Tags:** `context`, `navigation`, `agents`  
**Context:** The audience needs a small entrypoint and deeper detail on demand.
**Symptoms:** Large index mixes summary and exhaustive procedures. **Consequences:**
Readers miss key facts; agents consume irrelevant context. **Alternative:** Keep
an index with task-based links and load one focused reference. **Example:**
`SKILL.md` selects `coverage`; that module links to the manifest/tool details.
**Validate:** A reader can choose a path from the entrypoint without reading all
references, and links resolve.

## Reference first, explanation nearby

**Tags:** `API`, `schemas`, `generated-docs`  
**Context:** Consumers need exact, stable lookups. **Symptoms:** Guides duplicate
parameter lists or readers cannot locate the contract. **Consequences:** Conflicting
values and slow lookups. **Alternative:** Keep exact fields in a canonical
reference and explain decisions in a linked guide. **Example:** An event schema
owns envelope fields; a consumer guide explains retry handling. **Validate:**
Verify the contract against implementation and ensure the guide points to it.

## Executable examples

**Tags:** `examples`, `validation`, `onboarding`  
**Context:** Readers learn by trying an operation. **Symptoms:** Snippets omit
imports, versions, inputs, or expected output. **Consequences:** Copy/paste
failures and unsafe experimentation. **Alternative:** Use a tested fixture or a
small static example when execution is unsafe. **Example:** A Python snippet is
AST-checked and run only by the project's isolated doctest harness. **Validate:**
Record exact command/version/effects; label unsupported or skipped examples.

## Evidence-based documentation

**Tags:** `audit`, `traceability`, `source-of-truth`  
**Context:** Claims may affect safety, contracts, or costly operations.
**Symptoms:** “Guaranteed” claims with no source or scope. **Consequences:**
Readers rely on unsupported behavior. **Alternative:** Map material claims to
code/spec/test/decision/revision and distinguish evidence classes. **Example:**
“The integration test asserts retries up to three times” instead of “the system
always retries three times.” **Validate:** Check each cited source supports the
claim and state what it cannot prove.

## Audience-specific navigation

**Tags:** `audience`, `information-architecture`, `discoverability`  
**Context:** Users, operators, developers, and maintainers need different tasks.
**Symptoms:** One giant guide mixes setup, reference, and production response.
**Consequences:** Readers cannot locate relevant steps. **Alternative:** Keep
shared canonical facts and provide task-based entry paths for each audience.
**Example:** A README links separately to installation, API reference, and
operations. **Validate:** Test representative tasks with the intended audience;
link count alone is not discoverability.

## Independent review

**Tags:** `review`, `high-impact`, `verification`  
**Context:** A document is extensive, critical, or based on complex research.
**Symptoms:** Reviewer only receives author's summary. **Consequences:** Shared
assumptions and omissions pass unnoticed. **Alternative:** Use a different
reviewer with access to raw sources for one bounded pass. **Example:** A
migration-guide reviewer inspects migration files and staging evidence.
**Validate:** Track required issues separately from preferences and confirm
corrections against sources.

## Generated reference documentation

**Tags:** `generation`, `APIs`, `source-boundary`  
**Context:** Machine-readable contracts or public symbols change frequently.
**Symptoms:** API lists are manually copied. **Consequences:** Reference drifts
from declared source. **Alternative:** Generate stable lookup details, then add
human guides for meaning and workflows. **Example:** Rustdoc generates public
crate reference from public API docs. **Validate:** Reproduce from clean source,
review output, and preserve source/version/command links.

## Documentation impact analysis

**Tags:** `change`, `impact`, `maintenance`  
**Context:** Code/contracts change and candidate docs need review. **Symptoms:**
Release misses a public contract update. **Consequences:** Downstream consumers
are surprised or follow stale steps. **Alternative:** Trace diff to symbols,
schemas, owners, generator inputs, and explicit mappings. **Example:** Changed
OpenAPI source points to generated reference and integration guide. **Validate:**
Report confirmed relationships, heuristic leads, and checked non-impacts with
revision boundary.
