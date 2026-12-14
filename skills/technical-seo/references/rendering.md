# Rendering and JavaScript SEO

## Choose architecture by route needs

Rendering mode is an implementation decision, not a universal SEO rule:

- **SSR:** useful when a public response depends on request-time data or freshness.
- **SSG/prerendering:** useful for stable public pages that can be built ahead of time.
- **ISR/revalidation:** useful when static output needs controlled refresh without a full rebuild.
- **CSR:** reasonable for private, authenticated, or interaction-heavy application areas. Public content can also be indexed by some engines when rendered successfully, but discovery, latency, resource failure, and non-Google crawler behavior need consideration.
- **Hybrid rendering:** often best when public landing pages and private product flows have different needs.

Do not migrate a working client-rendered application to SSR merely because it uses JavaScript. First demonstrate a meaningful discovery, rendering, latency, content parity, or crawler compatibility issue. Avoid dynamic rendering as a general crawler workaround; Google describes it as a workaround with added complexity rather than the recommended default.

## Verify the actual page lifecycle

For representative routes, compare:

1. HTTP status and headers.
2. Initial response HTML (before JavaScript).
3. Rendered DOM after required scripts and data loads.
4. User-visible content and accessible links.
5. Search crawler rendering or URL inspection, if available.

Check primary text, navigation links, title, description, canonical, robots directives, hreflang, and JSON-LD. Look for hydration errors, client-side route fallbacks returning `200` for missing pages, blocked scripts/data, interaction-gated content, delayed metadata changes, duplicate canonicals, and content disappearing after hydration.

Search engines and browser agents have different rendering capabilities. A crawler may queue rendering separately; third-party bots may use raw HTML only. Provide meaningful page content and crawlable links in a robust response when public discovery matters. Do not assume a successful browser render means every crawler sees the same thing.

## Validation

Use source inspection for build architecture, a browser or renderer to compare DOMs, HTTP inspection for status/headers, and the relevant search-engine inspection tool for crawler output. If no browser is available, state that rendered behavior was not measured. If no network is available, use local build artifacts and state that deployed response behavior remains unknown.

Sources: [Google JavaScript SEO basics](https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics), [dynamic rendering guidance](https://developers.google.com/search/docs/crawling-indexing/javascript/dynamic-rendering), and [Google AI technical structure guidance](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide).
