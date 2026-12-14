# Transport security and mobile parity

## HTTPS and host behavior

Verify certificate validity, hostname coverage, HTTP-to-HTTPS behavior, preferred host (for example, `www` or apex), mixed-content dependencies, and redirect destinations. Align redirects, canonicals, internal links, and sitemap URLs with the chosen host and protocol. A broken TLS certificate or redirect loop is a user and crawler availability problem.

Google's 2014 announcement described HTTPS as a lightweight ranking signal; treat it primarily as an important transport-security baseline, not a promised SEO gain. Do not describe security headers as ranking factors. Content Security Policy, HSTS, frame protections, MIME sniffing protections, and referrer policies are security controls with application-specific tradeoffs. Review them as security posture unless a specific crawler or rendering failure is demonstrated. Never weaken TLS or access controls to silence an SEO report.

Measure actual HTTP responses and certificate details with an approved network/hosting tool. A static artifact scan cannot establish TLS, headers, redirect chains, mixed content, or host ownership. Keep results separate from `robots.txt` and HTML metadata checks.

## Mobile-first crawling and parity

Google primarily indexes from a mobile crawler. A separate mobile site is not a universal technical requirement, but important content, links, metadata, structured data, and robots directives should not disappear on the mobile version. Do not require user interaction to load primary content. Compare viewport-specific responses and rendered layouts when the application serves different HTML or content by device.

Responsive layout, readable content, stable media dimensions, and unobstructed user journeys are sound web practices. Distinguish mobile usability and accessibility issues from direct indexing defects, and distinguish both from Core Web Vitals. Use field data for real-user performance and browser tests for layout/interaction behavior.

AMP is not a general ranking requirement. Audit any retained AMP routes for equivalent content, canonical relationships, response behavior, and user experience; do not recommend new AMP work without a product-specific reason.

Sources: [Google mobile-first indexing guidance](https://developers.google.com/search/docs/crawling-indexing/mobile/mobile-sites-mobile-first-indexing), [HTTPS as a lightweight signal](https://developers.google.com/search/blog/2014/08/https-as-ranking-signal), [Google page experience guidance](https://developers.google.com/search/docs/appearance/page-experience), and [HTTP semantics](https://www.rfc-editor.org/rfc/rfc9110.html).
