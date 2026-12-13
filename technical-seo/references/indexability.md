# Indexability, canonicalization, and HTTP behavior

## Determine intended eligibility first

For every route, establish whether it is public and intended to appear in search. Authentication, staging policy, thin/empty state, legal restrictions, user-specific data, and product purpose matter. A private page should remain protected even if an indexability check fails.

Inspect status code, redirect target and chain, `X-Robots-Tag`, HTML robots metadata, canonical, rendered output, and any conflicting HTTP/HTML signals. A `200` does not guarantee indexation; it makes content eligible for further processing. Search-engine reports are needed to make claims about actual indexing.

## Robots directives and status

Use `noindex` for an accessible page that should not appear in search. Do not block that page in `robots.txt` if the crawler must read its `noindex`. Use authentication for confidential material. Handle removed content with a truthful `404`/`410` as appropriate; use a permanent redirect when the content has a close replacement and a temporary redirect when the move is temporary. Avoid redirect chains and loops; validate each hop and final status.

Search engines differ in their details. Google documents that persistent 5xx responses reduce crawl rate and may eventually lead to indexed URL removal; 4xx responses are treated as unavailable. Verify the current crawler-specific documentation before using these as assumptions for another engine.

## Canonical URLs and duplicates

Canonical declarations are hints/signals rather than access controls or guaranteed commands. For similar or duplicate pages, align the preferred URL across HTML `rel="canonical"`, redirects where appropriate, internal links, and sitemap entries. A self-referencing canonical is a useful consistency check but canonical markup is not mandatory on every page.

Investigate conflicting canonicals, canonicals to unrelated or non-equivalent content, redirects away from the declared URL, blocked canonical targets, and locale pages canonicalized to a different language. Tracking and sorting parameters need a deliberate policy; do not strip parameters that change user-visible content or represent distinct valuable pages.

Robots.txt is not canonicalization. Do not use `noindex` as a substitute for canonical signals on duplicates if the goal is consolidation. A sitemap is a weak canonical hint, not an indexation guarantee.

## Pagination and faceted routes

Ensure each valuable collection page has a unique, crawlable URL and links to the next page without relying on a fragment or interaction that emits no URL. Google no longer uses `rel="next"`/`rel="prev"` as a pagination signal; the links themselves can still aid discovery. Decide whether each filter combination deserves a search landing page. Keep high-value facet pages crawlable and indexable; control unbounded low-value spaces with a consistent URL, canonical, robots, or noindex strategy.

## Verification

For each representative URL, record expected policy and actual response/HTML policy side by side. Check raw HTML and rendered DOM for duplicate or contradictory directives. Follow redirects, fetch the canonical target, check its status and indexability, and compare sitemap/internal links. Use Search Console URL Inspection or another engine's webmaster tool only when that property and capability are genuinely available.

Sources: [canonicalization](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls), [robots meta and headers](https://developers.google.com/search/docs/crawling-indexing/robots-meta-tag), [HTTP status codes](https://developers.google.com/crawling/docs/troubleshooting/http-status-codes), and [pagination guidance](https://developers.google.com/search/docs/specialty/ecommerce/pagination-and-incremental-page-loading).
