# Information architecture for technical documentation

Use this reference for `organize`, documentation maps, large or multi-domain
repositories, repeated discovery failures, and decisions about where canonical
content belongs. Structure should follow real consumers, ownership, and retrieval
tasks. It is a model for navigation, not a mandate to reorganize every project.

## Model the information before directories

Start with an inventory and a content model. For each document or content unit,
capture the fields that will affect use or maintenance:

- stable topic or contract identity;
- purpose and task it supports;
- intended audience and expertise;
- domain/component and owner;
- content type (for example reference, tutorial, runbook, ADR, generated API);
- canonical source and dependencies;
- lifecycle state, product/version scope, and review trigger;
- visibility, sensitivity, and publication destination where relevant.

Do not add every field to front matter. A spreadsheet, manifest, CMS model, or
plain index can be enough. Add metadata when it improves retrieval, ownership,
versioning, localization, or automation.

Distinguish three structures that often get conflated:

- **Information architecture:** the relationships and organizing concepts for
  the content set.
- **Taxonomy:** controlled categories, facets, and synonyms used to classify or
  retrieve content. The taxonomy need not mirror the menu or filesystem.
- **Navigation:** visible routes through a subset of the content, including
  indexes, cross-links, breadcrumbs, search, and task-oriented entry points.

One topic can belong to multiple domains, products, audiences, or workflows.
Represent that with tags, links, or a deliberate cross-domain index rather than
duplicating its canonical text in several directory trees.

## Canonical sources and reuse

Give each current contract one canonical source. Explain which source owns which
fields when related artifacts coexist (for example an OpenAPI schema owns
request shape while a guide explains authentication workflow and failure
handling). Link explanatory content to the reference; do not mirror volatile
fields by hand.

Reuse content when it has stable semantics and multiple genuine consumers.
Prefer small shared facts, schemas, and versioned snippets. Avoid turning every
paragraph into an include: excessive indirection makes preview, translation,
versioning, search, and local reading harder. Keep examples near the task they
teach unless a generated catalog is demonstrably better.

Generated and authored content need separate ownership. Mark generated output,
keep its source and command discoverable, and route edits to the source. Never
place human-edited exceptions inside a file that regeneration will overwrite.

## Hierarchy, labels, and discoverability

Use the shallowest hierarchy that makes ownership and task relationships clear.
Deep structures can express complex products; flat structures reduce navigation
steps but can become long lists. The right balance depends on the number of
topics, relationships, search quality, and reader mental models.

Name pages and links with terms readers use. Include canonical product names,
domain synonyms, acronyms, and deprecated names in search metadata or a glossary
when they help users find the right page. Do not surface every internal synonym
in visible navigation. Put high-value starting points on the README or domain
index, and link across neighboring tasks where a reader is likely to continue.

Discoverability has several paths: browse, search, links from code/CLI/help,
error messages, onboarding, and external search. A page with inbound links can
still be hard to discover if labels are vague or the page solves no clear task.
An orphan detector is a useful lead, not proof that a page is unnecessary.

For significant restructuring, sample real tasks and ask readers to find a
specific item. Card sorting can reveal reader grouping; tree testing can test a
proposed hierarchy; search logs and support questions can expose missing terms.
Use them when the decision is consequential and representative users are
available, not as a ritual for a small docs folder.

## Diátaxis as a content lens

Diátaxis distinguishes four reader needs: learning through a tutorial,
completing a task through a how-to, looking up facts in reference, and
understanding a concept through explanation. It is useful for detecting mixed
purpose pages, naming content, and deciding what a reader needs at a given
stage. It can be adopted gradually.

Its advantages are a lightweight shared vocabulary, clearer page purpose, and a
way to identify missing content from user needs. Its limits are that a content
model is not a complete taxonomy, navigation design, ownership system, lifecycle
or access-control model. Some real documents combine types (for example a
runbook may include a brief explanation and a reference table); split only when
doing so improves use. A small package may need a README, API reference, and one
guide instead of four visible categories. Do not make empty `tutorials/`,
`how-to/`, `reference/`, and `explanation/` directories just to satisfy a
framework.

Choose a simpler structure when the collection is small, ownership boundaries
are obvious, search/navigation is already effective, or framework terms do not
match users' tasks. Preserve a working structure unless evidence shows a problem.

## Monorepos and multi-audience products

For a monorepo, decide where a topic is owned based on domain and consumer:

- package-level docs close to a library may match its release lifecycle;
- a central portal can provide cross-cutting navigation and deployment docs;
- API references can be generated beside package source and gathered in an
  aggregate index;
- operational docs may belong with the service/team that can maintain them.

Map cross-package dependencies without forcing every team into the same physical
layout. Keep local navigation near a package and a small central documentation
map for discovery. Document version compatibility across releases explicitly.

For multiple audiences, state the entry task and prerequisites. Put user,
developer, operator, maintainer, API-consumer, and agent-facing explanations in
locations that fit their release/security needs. Use a common reference with
audience-specific guides where facts are shared; do not fork the same contract.

## Ownership, lifecycle, and documentation maps

Assign a maintainer for volatile, safety-critical, or externally consumed
content. A page owner owns review and correctness, not necessarily every edit.
Define review triggers such as a schema change, release, deprecation, operational
incident, ownership change, or source-generator upgrade. Use explicit versions
or “applies to” scope when claims differ across releases.

A documentation map should answer: where to start, what is canonical, who owns
the main domains, where generated references come from, and which content is
historical or versioned. It need not enumerate every page if search already does
that well.

## Validate the architecture

- Inventory pages, titles, links, code references, generated markers, ownership,
  audience, and orphan candidates.
- Trace representative reader tasks from entry point to canonical answer.
- Check that a document has one owner and that aliases/link hubs do not repeat
  current claims.
- Repair relative links and anchors after moves; check images, inbound links,
  CLI/help links, package metadata, and known external references.
- Recheck renderer behavior for Markdown extensions used in navigation or
  callouts.
- Compare the intended map with the realized link graph, then use human judgment
  to resolve ambiguous ownership and intentional orphan pages.

The bundled inventory and graph commands report structural signals only. Read
[`SOURCES.md`](../SOURCES.md) for source provenance, including the Diátaxis and
IA research used for this synthesis.
