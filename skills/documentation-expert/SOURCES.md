# Sources and provenance

Research snapshot checked **2026-12-13**. The skill's guidance is an original
synthesis; it does not reproduce source prose, standards, or templates. Links
are provided for verification. Where a source's license is not stated below,
that means no license conclusion is made here. Check the source or repository
before copying or adapting its material. Current versions and supported features
can change; verify them against the target project's installed toolchain.

## Documentation frameworks and craft

| Source | Version / date checked | Contribution to this skill | Attribution and reuse |
| --- | --- | --- | --- |
| [Diátaxis](https://diataxis.fr/) and [Applying Diátaxis](https://diataxis.fr/how-to-use-diataxis/) | Living framework; checked 2026-12-13 | Four user needs (tutorial, how-to, reference, explanation); apply incrementally to content and structure. Its own guidance cautions against empty category directories and requires no universal implementation structure. | Copyright notice names Daniele Procida. No source text or diagrams reproduced. Check current site terms before reuse. |
| [Google developer documentation style guide](https://developers.google.com/style) | Living guide; checked 2026-12-13 | Clear technical prose, project-specific conventions first, and permission to depart from general guidance when domain clarity requires it. | Linked as editorial guidance; no text copied. Follow the source's reference hierarchy for Google's own writing. |
| [Microsoft Writing Style Guide](https://learn.microsoft.com/en-us/style-guide/welcome/) | Living guide; checked 2026-12-13 | Plain, consistent user-facing and technical writing; use selectively when the product's voice and audience fit. | Linked as a reference; no text copied. |
| [Write the Docs software documentation guide](https://www.writethedocs.org/guide/) and [Docs as Code](https://www.writethedocs.org/guide/docs-as-code/) | Living community guide; checked 2026-12-13 | Documentation discoverability and lifecycle; version control, review, and automated checks where they improve the workflow. | Community-authored resource. No content copied; check page/repository terms for reuse. |
| [The Good Docs Project](https://www.thegooddocsproject.dev/) and [Terms of Use](https://www.thegooddocsproject.dev/terms-of-use) | Template release shown as v1.6.0 on the site; checked 2026-12-13 | Template research as a way to reduce blank-page cost; templates should be adapted to a real audience and system. | Its terms say each reusable resource has its own license; its templates repository uses MIT No Attribution (MIT-0) per project licensing notes. No TGDP templates are copied into this skill. |
| Bhatti, Corleissen, Lambourne, Nunez, and Waterhouse, [*Docs for Developers: An Engineer's Field Guide to Technical Writing*](https://link.springer.com/book/10.1007/978-1-4842-7217-6), 1st ed. | 2021 | User needs, writing workflow, publishing, measurement, and maintenance. | Copyrighted book; cited as further reading, not reproduced. |
| Bhatti et al., [*Docs for Developers*, 2nd ed.](https://link.springer.com/book/10.1007/979-8-8688-2509-5) | 2nd ed., published 2026-06-15/16 per publisher; checked 2026-12-13 | Current further reading on developer documentation and documentation operations. | Copyrighted book; cited as further reading, not reproduced. |
| [Nielsen Norman Group: Information Architecture study guide](https://www.nngroup.com/articles/ia-study-guide/) and [IA vs. sitemap](https://www.nngroup.com/articles/information-architecture-sitemaps/) | Living articles; checked 2026-12-13 | Distinctions among information architecture, navigation, taxonomy, and research; card sorting/tree testing are options for meaningful findability questions. | Linked research summaries; no text or figures copied. |
| [Google Research: Information Retrieval](https://research.google/research-areas/information-retrieval/) | Research area; checked 2026-12-13 | Retrieval, query vocabulary, and the need to optimize for real information-seeking tasks rather than directory elegance. | Linked for further study; no research claims are copied or attributed beyond the source. |

## Specifications and rendering

| Source | Version / date checked | Contribution to this skill | Attribution and reuse |
| --- | --- | --- | --- |
| [CommonMark specification](https://spec.commonmark.org/) | 0.31.2 (2024-01-28) listed as latest on 2026-12-13 | Portable Markdown baseline and renderer-aware link/anchor validation. | The specification states CC BY-SA 4.0. No specification text or test corpus is bundled. |
| [GitHub Flavored Markdown specification](https://github.github.com/gfm/) | 0.29-gfm (2019-04-06) displayed on 2026-12-13 | GitHub-specific extensions and reminder that GitHub rendering includes sanitization and may differ from other renderers. | The page identifies its CommonMark basis; this package does not reproduce the spec and makes no license inference from that relationship. Check the current upstream license notice before reuse. |
| [OpenAPI Specification](https://spec.openapis.org/oas/) | Versions 3.2.1, 3.2.0, 3.1.2, 3.1.1, 3.1.0, 3.0.4, and 2.0 listed when checked; latest listed patch/revision applies according to upstream | HTTP API contract modeling and structured-source generation. The tool support in this skill is explicitly scoped to JSON documents and a small manifest format. | Specification is linked, not embedded. Use the license attached to the chosen OAS release/repository; no license is asserted here. |
| [AsyncAPI Specification](https://www.asyncapi.com/docs/reference/specification/v3.1.0) | 3.1.0 source checked 2026-12-13 | Message-driven API contracts, channels, operations, message schemas, and explicit protocol boundaries. | Upstream specification identifies Apache License 2.0. No specification content is copied. |
| [JSON Schema documentation](https://json-schema.org/docs) and [specifications](https://json-schema.org/specification) | Versioned specifications; check the selected dialect for each task | Machine-readable structure and constraints; schemas are contracts with dialect/version implications. | Linked only; license terms vary by repository/page. No source content copied. |
| [RFC 7764: Markdown and variants](https://www.rfc-editor.org/rfc/rfc7764.html) | RFC 7764, 2016-02 | Helps explain why named Markdown dialects and renderer checks matter. | RFC is linked, not reproduced. |

## Generators and language documentation

| Source | Version / date checked | Contribution to this skill | Attribution and reuse |
| --- | --- | --- | --- |
| [TypeDoc guides](https://typedoc.org/guides/) | Current site checked 2026-12-13 | TypeScript API references, entry points, validation, and generated output options. | Official tool documentation linked; no content copied. |
| [JSDoc guide](https://jsdoc.app/guides/getting-started) | Current site checked 2026-12-13 | JavaScript doc comments and generated API documentation. | Official tool documentation linked; no content copied. |
| [Rustdoc Book](https://doc.rust-lang.org/stable/rustdoc/) | Stable docs checked 2026-12-13 | Rust API documentation and doctest conventions. Always verify against the project's installed toolchain. | Official Rust documentation linked; no content copied. |
| [PEP 257: Docstring Conventions](https://peps.python.org/pep-0257/) | PEP 257, 2001-06-29 | Python docstring purpose and conventions, not a universal requirement to document every implementation detail. | PEP is linked; no text copied. |
| [Python `argparse` documentation](https://docs.python.org/3/library/argparse.html) | Python docs checked 2026-12-13 | CLI help and discoverable option contracts. | Official Python documentation linked; no content copied. |

## Decisions and source-of-truth practice

| Source | Version / date checked | Contribution to this skill | Attribution and reuse |
| --- | --- | --- | --- |
| Michael Nygard, [Documenting Architecture Decisions](https://www.cognitect.com/blog/2011/11/15/documenting-architecture-decisions) | 2011-11-15 | Short records that capture forces, a single decision, status, and consequences; retain superseded history. | Cognitect states it waived copyright and related rights to the article to the extent possible under law (CC0 dedication). This skill paraphrases the pattern and cites the source. |
| [UK Government Digital Service: Architecture decisions](https://gds-way.digital.cabinet-office.gov.uk/standards/architecture-decisions.html) | Living guidance; checked 2026-12-13 | ADR lifecycle and keeping decision changes traceable. | Linked guidance; no text copied. |

## Research method

Primary specifications and official tool documentation define structured
contracts and tool behavior. Maintained style guides and documentation
communities inform writing and workflow. IA research and books provide
additional models, not mandatory project structures. Where sources disagree,
prefer the target project's explicit contract and exact installed tool version,
and record unresolved conflicts. This catalog is a research map, not a claim
that every idea has identical evidence strength or applies to every project.
