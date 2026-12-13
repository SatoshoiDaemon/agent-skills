# Page metadata

Treat each page's metadata as a representation of its visible content and purpose. Inspect the delivered HTML and rendered result; repository templates alone may not reveal deployment behavior.

## Core tags

- Provide a meaningful `<title>` for each public page, aligned with the visible heading and page purpose. Search engines may rewrite title links. Avoid repetitive boilerplate and keyword stuffing.
- A meta description can help describe a page, but search snippets are often generated from page content and may differ by query. Use specific, useful summaries; there is no universal character limit or guarantee that the supplied description will be shown.
- Use a canonical only when the page has a deliberate preferred URL. Avoid conflicting, malformed, non-equivalent, or language-mismatched targets.
- Set robots directives intentionally. Check `meta` and `X-Robots-Tag`, including deployment defaults and route inheritance.
- Use the document language and accessible page structure for users and assistive technology. These are not substitutes for localized URLs and hreflang where applicable.

## Social sharing metadata

Open Graph (`og:title`, `og:description`, `og:type`, `og:url`, `og:image`) and X/Twitter card metadata express share-preview attributes that consuming platforms may use. Check absolute, reachable image URLs and consistency with the page. These tags are not universal search ranking directives. The former official X Cards markup pages currently redirect to the general X Developer Platform overview; treat current X ingestion, exact card types, tag precedence, image limits, and cache behavior as unverified until a current official specification or direct platform test confirms them. Do not repeat remembered numeric limits as current facts.

## Dynamic metadata and consistency

Generate metadata from the same trusted route/content model that supplies visible page content. Test representative dynamic routes, missing records, pagination, locale variants, and error states. Critical values should be present in initial HTML when feasible and must not become contradictory after hydration. Avoid injecting private or personalized data into public metadata.

Validate title, description, canonical, robots, Open Graph and card tags together. The title may be abbreviated or rewritten by search engines; evaluate clarity and consistency rather than fixed pixel or character counts. Do not infer a result-page appearance from HTML metadata alone.

Sources: [Google title-link guidance](https://developers.google.com/search/docs/appearance/title-link), [snippet guidance](https://developers.google.com/search/docs/appearance/snippet), [robots directives](https://developers.google.com/search/docs/crawling-indexing/robots-meta-tag), [Open Graph protocol](https://ogp.me/), and the [current X Developer Platform overview](https://docs.x.com/overview) (card-specific legacy URLs redirect to it).
