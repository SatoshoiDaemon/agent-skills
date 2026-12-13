# Source catalog

Sources reviewed on **2026-12-13**. Search-engine policies, crawler identities, feature eligibility, API schemas, thresholds, and agent installation paths change. Re-check the relevant primary source when making a current recommendation. The reference notes distinguish standards, official product guidance, engineering practice, and emerging proposals; the catalog itself does not turn guidance into universal requirements.

## Agent Skills specification and agent packaging

- [Agent Skills specification](https://agentskills.io/specification) — folder structure, `SKILL.md`, YAML frontmatter, relative resources, and progressive disclosure.
- [OpenAI skills documentation](https://developers.openai.com/plugins/concepts/skills) — skills for Codex/ChatGPT, instructions and optional resources.
- [Codex CLI skill installation reference](https://developers.openai.com/api/reference/cli) — documented Codex and Claude project/user paths; installation behavior may depend on the CLI version.
- [Gemini CLI Agent Skills guide](https://github.com/google-gemini/gemini-cli/blob/main/docs/cli/using-agent-skills.md) — current discovery tiers and installation commands.
- [Claude Code skills documentation](https://docs.anthropic.com/en/docs/claude-code/skills) — verify current install/discovery conventions before deployment.

The skill uses only the open file format and portable resources. Its package has been tested locally; other agent runtimes have not been executed as part of this implementation.

## Google Search and crawling

- [Google Search Essentials](https://developers.google.com/search/docs/essentials)
- [Crawling and indexing overview](https://developers.google.com/search/docs/crawling-indexing)
- [Robots.txt overview](https://developers.google.com/search/docs/crawling-indexing/robots/intro)
- [Robots meta and X-Robots-Tag](https://developers.google.com/search/docs/crawling-indexing/robots-meta-tag)
- [Crawl budget](https://developers.google.com/crawling/docs/crawl-budget)
- [Managing faceted navigation](https://developers.google.com/search/docs/crawling-indexing/crawling-managing-faceted-navigation)
- [Crawlable links](https://developers.google.com/search/docs/crawling-indexing/links-crawlable)
- [Canonicalization](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls)
- [HTTP status codes and Google crawlers](https://developers.google.com/crawling/docs/troubleshooting/http-status-codes)
- [URL structure](https://developers.google.com/search/docs/crawling-indexing/url-structure)
- [Pagination and incremental page loading](https://developers.google.com/search/docs/specialty/ecommerce/pagination-and-incremental-page-loading)
- [Site moves with URL changes](https://developers.google.com/search/docs/crawling-indexing/site-move-with-url-changes)
- [XML sitemap guidance](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap)
- [JavaScript SEO basics](https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics)
- [Dynamic rendering guidance](https://developers.google.com/search/docs/crawling-indexing/javascript/dynamic-rendering)
- [Localized versions and hreflang](https://developers.google.com/search/docs/specialty/international/localized-versions)
- [Multilingual and multi-regional sites](https://developers.google.com/search/docs/specialty/international/managing-multi-regional-sites)
- [Google title links](https://developers.google.com/search/docs/appearance/title-link)
- [Search snippets and descriptions](https://developers.google.com/search/docs/appearance/snippet)
- [Structured data introduction](https://developers.google.com/search/docs/appearance/structured-data/intro-structured-data)
- [General structured data policies](https://developers.google.com/search/docs/appearance/structured-data/sd-policies)
- [Structured data Search feature gallery](https://developers.google.com/search/docs/appearance/structured-data/search-gallery)
- [Google generative AI Search guidance](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide)
- [Google crawler and fetcher overview](https://developers.google.com/crawling/docs/crawlers-fetchers/overview-google-crawlers)
- [Google mobile-first indexing guidance](https://developers.google.com/search/docs/crawling-indexing/mobile/mobile-sites-mobile-first-indexing)
- [Google HTTPS signal announcement](https://developers.google.com/search/blog/2014/08/https-as-ranking-signal)
- [Google page experience guidance](https://developers.google.com/search/docs/appearance/page-experience)

## Performance and web platform

- [Web Vitals](https://web.dev/articles/vitals)
- [Core Web Vitals thresholds](https://web.dev/articles/defining-core-web-vitals-thresholds)
- [PageSpeed Insights: field and lab data](https://developers.google.com/speed/docs/insights/v5/about)
- [Chrome Lighthouse overview](https://developer.chrome.com/docs/lighthouse/overview)
- [Chrome UX Report](https://developer.chrome.com/docs/crux)
- [MDN: HTTP response status codes](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Status)
- [MDN: `rel="canonical"` relationship](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Attributes/rel)
- [Open Graph protocol](https://ogp.me/)
- [X Developer Platform overview](https://docs.x.com/overview) — the former official X Cards markup-reference URLs redirect here as checked 2026-12-13; current card-specific requirements are not documented on the destination.

## Structured data, protocols, and other engines

- [Schema.org documentation](https://schema.org/docs/documents.html)
- [Sitemaps protocol](https://www.sitemaps.org/protocol.html)
- [RFC 9309: Robots Exclusion Protocol](https://www.rfc-editor.org/rfc/rfc9309.html)
- [RFC 3986: URI Generic Syntax](https://www.rfc-editor.org/rfc/rfc3986.html)
- [RFC 9110: HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110.html)
- [Bing Webmaster Guidelines](https://www.bing.com/webmasters/help/webmaster-guidelines-30fba23a)
- [IndexNow documentation](https://www.indexnow.org/documentation)

## Lineage and licenses

- [Primary open-source reference: AgriciDaniel/claude-seo](https://github.com/AgriciDaniel/claude-seo), inspected at commit `b209a0976b2bf5b1363c537c2505a53c2680316f`; MIT license. See [NOTICE.md](../NOTICE.md) for inspection scope and capability mapping.
- The upstream extensions can carry their own license terms. No extension code or bundled component is included in this skill.
- External documentation is linked, not bundled. No third-party documentation text or code sample has been copied into this package.
