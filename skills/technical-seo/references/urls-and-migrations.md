# URL architecture and migrations

## URL design

Use stable, meaningful, readable paths that reflect actual information architecture. Choose case, trailing slash, host, protocol, and parameter policies consistently. Avoid generating limitless crawlable combinations of filters, sort orders, sessions, or tracking values. Do not rename URLs solely to include more keywords or impose one universal folder structure.

For each URL variant, document whether it is a distinct resource, a duplicate, a temporary view, or an obsolete alias. Use redirects/canonicals/links/sitemap membership consistently with that decision. Keep user-facing routes and API/asset paths distinct in analysis.

## Migration plan

Before a domain, protocol, path, host, CMS, or rendering migration:

1. Export old URLs from sitemaps, crawl data, analytics, logs, webmaster tools, and known route inventories where accessible.
2. Map each old URL to the closest equivalent new URL. Keep a one-to-one mapping where feasible; preserve useful query parameters and avoid unrelated catch-all redirects.
3. Prepare the new site's response behavior, robots policy, canonicals, metadata, localized routes, internal links, and sitemaps before launch.
4. Test redirect targets, loops/chains, status codes, content parity, robots/noindex removal, canonical targets, navigation, hreflang, and sitemap membership in a staging build.
5. At launch, enable the new behavior, update internal links and sitemap references, maintain old-to-new redirects, verify ownership and webmaster notifications if tools are available, then monitor logs and reports.
6. Keep redirects long enough for users and crawlers to discover the move. Monitor error rates and not-found routes. Roll back only with an explicit release plan; avoid bouncing between URL schemes.

The exact process varies with scale, domain variants, and search engine. A deployment must not expose staging content or accidentally retain global `noindex`/crawl blocks. Prepare a route map and reversible launch checklist.

Sources: [Google's site move guidance](https://developers.google.com/search/docs/crawling-indexing/site-move-with-url-changes), [URL structure guidance](https://developers.google.com/search/docs/crawling-indexing/url-structure), and [HTTP status guidance](https://developers.google.com/crawling/docs/troubleshooting/http-status-codes).
