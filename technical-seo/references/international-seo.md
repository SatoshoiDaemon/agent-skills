# International and multilingual SEO

Use distinct URLs for language or region variants when each version should be discoverable. Cookie-, browser-language-, or IP-only content switching can prevent crawlers and users from finding all versions. Avoid mandatory geo-redirects that make alternatives inaccessible.

## Hreflang clusters

- Declare actual alternate versions with valid language tags and optional region subtags. Use `x-default` only for a genuine fallback selector or default version.
- Each page in a cluster should reference itself and the same alternate set. Check reciprocal links and ensure targets resolve to the intended language/region page.
- Use one maintainable implementation method (HTML, HTTP headers, or sitemap) unless there is a documented reason to combine them. Multiple conflicting copies increase error risk.
- Keep each localized page canonical to its own preferred URL. Hreflang identifies alternates; it does not replace canonicalization or translate content.
- Keep locale URLs, rendered content, document language, metadata, internal language switchers, and sitemap membership aligned.

Language and region tags are not a substitute for genuinely localized visible content. Choose language-region variants based on the user's actual market, currency, service area, and content. Check all cluster members for reciprocal references after a URL change.

Google's current guidance states that hreflang values use supported language and region codes, every variation should list itself and the alternates, and Google infers language from content rather than the `lang` attribute alone. Requirements differ across engines; validate against the target engine's current documentation. Do not label translated pages as duplicates solely because their page templates are similar.

## Validation matrix

For each cluster, record source URL, declared language/region, canonical, alternate targets, target status, target canonical, reciprocal membership, content-language match, and any unavailable check. Treat missing reciprocity as a technical observation; assess severity based on cluster scale and intended targeting.

Sources: [localized versions and hreflang](https://developers.google.com/search/docs/specialty/international/localized-versions), [multilingual site guidance](https://developers.google.com/search/docs/specialty/international/managing-multi-regional-sites), and [canonicalization](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls).
