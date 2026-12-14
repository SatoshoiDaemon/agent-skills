# AI search, GEO, AEO, and crawler access

Use evidence tiers and separate technical eligibility from visibility or citation performance.

## Established technical foundations

Content must be discoverable and accessible to the relevant system to be considered. Strong technical SEO foundations—crawl access, indexable URLs, clear canonicalization, reliable rendering, descriptive structure, accurate facts, and useful content—remain relevant. Access is not a promise that a system will crawl, index, cite, or send traffic.

Treat each vendor's crawler and fetcher identities separately. Training crawlers, search index crawlers, user-triggered fetchers, browser agents, and product APIs can have different purposes and robots behavior. Confirm the current official bot list, user-agent token, IP/authentication policy, and purpose before making an access recommendation. Robots.txt is not authentication and cannot safely protect confidential content.

## Official search guidance

Google's current AI Search guidance says ordinary SEO fundamentals remain relevant; it does not require a special AI schema or `llms.txt` for Google Search. Google explicitly says `llms.txt` is ignored for Google visibility and does not provide a ranking benefit. It is optional if another consumer uses it. Bing's current webmaster guidance describes discovery, crawl efficiency, URL consolidation, structure, sitemaps, and IndexNow as useful for Bing/Copilot experiences. Do not generalize one vendor's policy to all answer engines.

Use clear headings, descriptive link text, accurate and attributable claims, named sources where useful, and semantically structured pages because these help people and machine readers. Avoid artificial chunking, repeated entity phrases, fabricated consensus, schema stuffing, paid/inauthentic mentions, and unsupported guarantees about citations.

## Emerging or experimental proposals

New files, markup, protocols, agent-facing tools, and “GEO scores” may be useful to a specific product or measured workflow, but their search impact is not established by existence alone. Mark them experimental until authoritative documentation or controlled evidence supports the claim. WebMCP and related agent interaction protocols change quickly; evaluate browser compatibility, security, user confirmation, and actual consumer support before adoption. The absence of a proposed file or protocol is not an SEO defect by itself.

Measure actual referrals, impressions, citations, or user outcomes using a documented source and time window where available. Search result observations are query-, market-, and time-specific. A manual sample or commercial visibility estimate is not a general ranking measurement.

Sources: [Google AI search guidance](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide), [Google crawler overview](https://developers.google.com/crawling/docs/crawlers-fetchers/overview-google-crawlers), [Bing Webmaster Guidelines](https://www.bing.com/webmasters/help/webmaster-guidelines-30fba23a), and [Bing IndexNow guidance](https://www.indexnow.org/documentation).
