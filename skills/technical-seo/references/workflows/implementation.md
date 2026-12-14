# Implementation workflow

Use during creation or extension of pages, routes, metadata, structured data, sitemaps, localization, or rendering behavior.

## 1. Read the application first

Identify its framework and version from manifests and configuration rather than assumptions. Trace a representative route through data loading, rendering, metadata, canonical construction, navigation, cache/revalidation, and deployment. Determine which routes are public, private, personalized, or intentionally excluded from search.

Pick the least complex rendering strategy that meets actual user, freshness, privacy, and operational needs. Static generation fits stable public content; server rendering can suit request-dependent public pages; client rendering can be appropriate for private or highly interactive flows. Hybrid routes and incremental regeneration are valid. A crawler's ability to execute JavaScript does not make initial HTML, error handling, or other crawlers irrelevant.

## 2. Define observable requirements

For each page type, specify:

- Stable, intentional URL and response status.
- Intended indexability, crawl access, and canonical target.
- Title, description, social metadata, and localized variants where relevant.
- Primary content and crawlable links available to the required user agents.
- Appropriate structured data, based only on facts visible to users.
- Sitemap inclusion policy and freshness signal source.
- Performance constraints and the measurement source used to verify them.
- Private-route access controls and exclusion behavior.

Prefer shared layout/template logic where pages truly share policy. Keep page-specific metadata derived from the same content model as the visible page. Avoid generic placeholder metadata, fabricated schema properties, keyword stuffing, and indexable empty/error states.

## 3. Implement with the smallest safe change

Use framework-native metadata and route mechanisms where they already exist. Avoid a new SEO abstraction when a small route-level change is sufficient. Keep canonical and robots directives consistent between initial HTML and hydrated output. Preserve stateful application behavior, authorization, caching semantics, and deployment contracts.

For structured data, select a Schema.org type that describes the visible entity and separately verify whether a search engine currently supports a corresponding feature. Structured data describes a page; it does not guarantee a rich result, indexing, or ranking.

## 4. Verify the built result

Run the project's existing build, lint, type, and test commands when available. Inspect generated HTML for representative public/private routes. Where possible, verify actual deployed status/headers/redirects and rendered DOM with a browser. Validate XML, JSON-LD syntax, internal links, canonical targets, robots directives, and locale clusters. Measure lab performance and obtain field data separately; disclose when field data has no sample.

Report changed files and behavior, evidence from the built output, validation performed, unavailable checks, and any product decision still needed. A source-code change alone is not evidence that deployed pages expose the intended behavior.
