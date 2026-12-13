# Notices and implementation lineage

## Reference project

The primary implementation reference was [AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo), cloned and inspected at commit `b209a0976b2bf5b1363c537c2505a53c2680316f` (`2026-12-01T04:24:55+02:00`). Its root project is MIT-licensed. This skill preserves the attribution and MIT terms for adapted concepts and any substantial material derived from that project. The upstream copyright notice is `Copyright (c) 2026 agricidaniel`.

This package is a reorganization and independent implementation, not a mirror of the upstream plugin. Its prose and scripts were newly written for the portable workflow; no upstream Python, JavaScript, hook, plugin manifest, data, prompt, image, or bundled third-party component was copied into this package. Any future copied/adapted upstream material must retain the upstream copyright/license notice and be recorded here with its path.

## Scope examined

The checkout contained 29 skills, 20 specialist agent prompt files, 11 optional integrations, 60+ operational Python/JavaScript scripts, Claude Code plugin manifests and hooks, architecture/install/command/integration documentation, and 203 pytest test modules. All skills, agent prompts, scripts, extension directories, and test modules were inventoried; the audit read and compared the technical SEO subset and relevant test/source implementations in detail. That subset includes `seo-technical`, `seo-audit`, `seo-page`, `seo-sitemap`, `seo-hreflang`, `seo-schema`, `seo-drift`, relevant portions of `seo-geo`, `seo-agentic`, and `seo-google`; specialist prompts for technical, sitemap, schema, performance, GEO, and agent readiness; local crawl/fetch/parse/page-check/render/sitemap/schema/drift/transport scripts; relevant security and portability tests; plugin/runtime documentation; and the Python dependency manifest.

The upstream test suite uses pytest and tests both deterministic checkers and their integration, network-safety, portability, and tool-specific behavior. Its operational package requires Python 3.11+ and a broad dependency set including HTML/XML parsers, Playwright, HTTP clients, reporting libraries, and Google API clients. Those runtime dependencies were not imported. This skill's scripts use Python 3.11+ standard library only and inspect local input files without making network requests.

## Capability mapping

| Upstream capability | Ported form | Disposition |
| --- | --- | --- |
| Crawlability, indexability, canonicals, directives, URL and redirect reasoning | `references/crawlability.md`, `references/indexability.md`, `references/urls-and-migrations.md`, audit/remediation workflows | Preserved and reworded; platform command invocations removed. |
| HTTPS/TLS, mobile parity, transport checks, and IndexNow | `references/transport-security.md`, `references/crawlability.md` | Preserved with context; network checker, automated submitter, and security-header scoring removed. |
| Sitemap discovery, validation, generation, URL quality | `references/sitemaps.md`; local sitemap validation in `scripts/audit_static_site.py` | Validation of local artifacts preserved; live discovery/generation left to the application's build or available tools. |
| Single-page/full-site audit orchestration and deterministic page checks | Five `references/workflows/*.md`; `scripts/audit_static_site.py` | Findings ledger and task modes preserved; multi-agent fan-out and forced category scoring removed. |
| Metadata and page checks | `references/metadata.md`; offline title/description/canonical/robots observations | Preserved with explicit context and no arbitrary global score. |
| JSON-LD/schema checks | `references/structured-data.md`; JSON syntax check | Syntax validation preserved; vendor rich-result tests remain optional external validation. |
| SSR/CSR/render comparison and performance | `references/rendering.md`, `references/performance.md` | Reasoning preserved; Playwright, Lighthouse, PSI, and CrUX become optional capabilities. |
| Hreflang and localized page parity | `references/international-seo.md` | Preserved as a specialized procedure. |
| SEO drift snapshots and comparison rules | `references/workflows/regression.md`; `scripts/compare_reports.py` | Reduced to interoperable JSON comparison; no SQLite runtime. |
| GEO, AI crawler access, structured content and agent access | `references/ai-search.md` | Kept with evidence tiers; unverified ranking claims, readiness scores, agent-access scaffolds, and compulsory WebMCP checks removed. |
| Audit prioritization and report deliverables | `references/workflows/audit.md` | Preserved without arbitrary category scores; includes confirmed/potential/recommendation/inconclusive/not-applicable classifications. |
| Search Console, PageSpeed, CrUX, analytics APIs | Capability-detection guidance and optional checks | Credentials/MCP/API setup flows removed; use only an already available authorized integration. |
| Subagents, slash commands, plugin marketplace/installers | Workflow selection in `SKILL.md` and workflow references | Replaced by one skill's explicit modes; no agent-specific delegation or installation machinery. |
| Claude Code hooks and managed runtime | Manual validation criteria and portable scripts | Proprietary hook/runtime behavior removed; no ambient tool interception or implicit code execution. |
| 29-skill suite areas for content/briefs, topic clusters, competitors, programmatic SEO, local/maps, backlinks, image generation, Shopify-specific commerce, paid vendor analytics, and broad campaign planning | None, except technical e-commerce/schema, metadata, performance, and crawl considerations covered by the references | Excluded because these are separate content, marketing, commerce-platform, or vendor-specific products outside this skill's technical SEO responsibility. |

## Third-party and external material

The scripts have no third-party package dependencies. External technical facts are attributed by direct links in [references/sources.md](references/sources.md). No third-party source code, proprietary API client, or documentation text is bundled. Official web documentation is treated as a linkable, changing source, not copied into the skill. The only upstream license inspected for reused material is the primary repository's MIT license; non-MIT materials and separately licensed extension components were not incorporated.
