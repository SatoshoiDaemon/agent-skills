# Crawlability and discovery

## Separate discovery, fetching, rendering, and indexation

A discovered URL may not be fetched; a fetched page may not render correctly; a rendered page may not be indexed; an indexed page may not be served. Report the stage that evidence covers. `robots.txt` is a crawler access convention, not authorization or a reliable deindexing control. Keep sensitive data protected with application access control.

Use standard links (`<a href="...">`) for important navigation and pagination. Links created only after user interaction, hidden behind unsupported controls, or represented solely as script data may be harder for crawlers and other clients to discover. Verify actual initial and rendered output rather than inferring from framework names.

## Robots.txt and page directives

Check the response status and body of `/robots.txt`, matching user-agent groups, `Allow`/`Disallow` patterns, and `Sitemap` declarations. A broad disallow can block a whole site, but whether that is accidental depends on the owner's intended policy. A crawler blocked from fetching a page cannot reliably read that page's `noindex` directive. Conversely, `noindex` is processed only when a crawler can fetch the response.

Robots rules do not protect private content. They can reveal paths and do not stop non-compliant clients. A robots outage or server error can have crawler-specific behavior; do not generalize one search engine's handling to all bots. Consult [RFC 9309](https://www.rfc-editor.org/rfc/rfc9309.html) for the protocol and vendor documentation for implementation details.

## Crawl capacity and URL spaces

Prioritize crawl-efficiency investigation for large or frequently changing sites, persistent server pressure, or logs showing that useful URLs are not being fetched. Crawl budget is not a default concern for every small site. Identify crawl traps such as unbounded calendars, session IDs, search results, faceted combinations, sort orders, and duplicate parameter forms. Keep valuable filtered landing pages intentionally discoverable; consolidate or constrain low-value near-duplicates using signals appropriate to their purpose.

Do not expect blocking already-crawled URLs to shift crawler capacity to other pages automatically. Avoid using `noindex` as a crawl-budget mechanism: crawlers must fetch the page to see it. Use robots controls for access/crawl policy, canonical signals for duplicate consolidation, and `noindex` when the page should not appear in search and can still be crawled.

## Internal discovery, orphans, and soft 404s

Compare the sitemap URL set, known route/content inventory, and internal links when available. A URL in a sitemap without meaningful internal links may be orphaned; the sitemap alone does not prove users or crawlers can navigate to it. Check important pages have useful, crawlable internal paths and not excessive depth for the site's architecture.

A `200` response containing an empty state, generic error, or “not found” message can be treated as a soft 404. Deleted content should return an appropriate not-found/gone status unless a genuinely equivalent replacement exists. Avoid redirecting unrelated removed URLs to the homepage. Assess actual response content and status together.

## Evidence checklist

- Requested URL, response status, headers, and complete redirect chain.
- `robots.txt` status, matching rules, and sitemap declarations.
- Internal HTML links and links present only after rendering or interaction.
- Representative crawl paths, facets, pagination, search routes, and error pages.
- Sitemap and application URL inventory comparisons.
- Server logs or webmaster reports when available, with date window and property.

For engines that support IndexNow, it can notify them about changed URLs. Treat it as a discovery/freshness mechanism for participating engines, not a Google indexing control or a guarantee of indexing. Verify current support, key-file placement, and submission requirements before implementation; do not submit credentials or private URLs.

Official sources: [robots.txt overview](https://developers.google.com/search/docs/crawling-indexing/robots/intro), [crawl-budget guide](https://developers.google.com/crawling/docs/crawl-budget), [faceted navigation](https://developers.google.com/search/docs/crawling-indexing/crawling-managing-faceted-navigation), [crawlable links](https://developers.google.com/search/docs/crawling-indexing/links-crawlable), [HTTP status behavior](https://developers.google.com/crawling/docs/troubleshooting/http-status-codes), and [IndexNow documentation](https://www.indexnow.org/documentation).
