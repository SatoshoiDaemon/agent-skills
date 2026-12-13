# XML sitemaps

A sitemap is a discovery and URL-preference hint. Submission does not guarantee crawling, indexation, or ranking. It complements useful internal links and does not replace crawlable navigation.

## Validate content and protocol

- Use UTF-8 XML and the Sitemaps namespace. A sitemap URL set contains absolute URLs on the eligible host scope; use a sitemap index for multiple child sitemaps.
- Protocol limits are 50,000 URLs or 50 MB uncompressed per sitemap. Split large collections and keep each referenced sitemap accessible.
- Include canonical, indexable URLs that the site owner wants discovered. Exclude redirects, errors, blocked URLs, private routes, non-canonical variants, and arbitrary parameter combinations.
- Keep `<lastmod>` truthful and based on a meaningful content change. `changefreq` and `priority` are optional and not reliable ranking controls.
- Ensure declared sitemaps exist and that sitemap indexes point to valid, intended children. Avoid stale or cross-environment URLs after a migration.
- Check sitemap discovery through robots declarations, root conventions, and webmaster tools only where available. Missing from the common location does not prove no sitemap exists.

## Local checker and limits

`scripts/audit_static_site.py` validates local `.xml` sitemap files and emits findings. It does not fetch URLs, verify that URLs return the listed content, follow sitemap-index children hosted remotely, test robots access, or guarantee full protocol validation. It rejects DTD/entity declarations and caps file size before parsing. Gzip-compressed sitemap validation and news/image/video extensions are outside its current scope.

For a live audit, fetch every declared and discovered sitemap using a bounded, authorized method. Compare its URLs with status, canonical, robots, internal links, and application route inventory. Record incomplete discovery and network errors separately.

Sources: [Google sitemap guidance](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap), [Sitemaps protocol](https://www.sitemaps.org/protocol.html), [robots.txt overview](https://developers.google.com/search/docs/crawling-indexing/robots/intro), and [Google migration guidance](https://developers.google.com/search/docs/crawling-indexing/site-move-with-url-changes).
