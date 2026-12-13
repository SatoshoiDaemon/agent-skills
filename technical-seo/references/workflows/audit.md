# Audit workflow

Use this workflow for an existing site, deployment, repository, or build. Load only technical references that match the target and findings.

## 1. Establish scope and capabilities

Record the requested host/repository, environment, page types, desired indexation, business-critical routes, release context, and any public/private boundary. Identify the tools actually available: source access, build artifacts, terminal, browser, public network, Search Console/Bing Webmaster, Lighthouse/PageSpeed/CrUX, logs, and analytics. Do not assume any are connected.

Select representative URLs from templates and meaningful states: homepage, category/listing, detail/product/article, pagination or facet, localized route, and an intentionally private/authenticated route where applicable. A small sample may expose template-wide issues but cannot establish complete site coverage. Record sample and discovery method.

If only source or a static build is available, say that live response headers, redirects, rendered behavior, crawler treatment, and index status were not measured. If no network is available, continue from local artifacts and mark remote checks inconclusive. Do not bypass authentication or crawl private routes without authorization.

## 2. Gather evidence in layers

Inspect, where available:

1. Repository routing, templates, metadata generation, sitemap/robots generation, authentication, and build/deploy configuration.
2. Initial response HTML and headers, including status and redirect chain.
3. Rendered DOM and navigation behavior in a browser, comparing critical text, links, title, robots directives, canonicals, and structured data with the initial HTML.
4. `robots.txt`, every discovered sitemap/index and referenced URL, internal links, representative parameter/facet behavior, and error pages.
5. Lab performance and real-user field data separately. Identify the tested URL/device, timestamp, data source, sample availability, and percentile.
6. Search-engine reporting or logs only when the relevant property/data source is connected and explicitly available.

Use `scripts/audit_static_site.py` on a local build when useful. It makes no requests; enable local-link checks only when URL-to-file routing matches the build. Do not infer live reachability or indexation from a local file scan.

## 3. Classify evidence and impact

For each observation, classify it as:

- **Confirmed problem:** direct evidence shows a mismatch with an explicit requirement or stated page intent.
- **Potential problem:** evidence is real, but intended behavior, affected scope, or crawler handling is unknown.
- **Recommendation:** an optional improvement supported by official guidance or sound engineering practice.
- **Inconclusive:** the necessary evidence or capability was unavailable or results conflict.
- **Not applicable:** the condition does not apply, with the reason recorded.

Severity reflects likely user/search impact and breadth. Critical is reserved for severe release-wide failures such as accidental `noindex`/crawl blocking of public pages or broken primary-host routing. High covers material template-wide discovery/indexing failures. Medium covers significant page-type or subset issues. Low is narrow or incremental. State the scope and rationale; there is no aggregate numeric score.

## 4. Produce the finding ledger

For each confirmed or potential problem, record:

| Field | Required content |
| --- | --- |
| ID | Stable category-based identifier, such as `TECH-INDEX-004`. |
| Category and severity | Technical area and Critical/High/Medium/Low with a short rationale. |
| Classification/confidence | Confirmed, potential, recommendation, inconclusive, or not applicable; explain uncertainty. |
| Evidence | Exact observed value, response, snippet, tool output, source location, or reproducible command. |
| Affected scope | URLs/files/templates sampled and known or unknown breadth. |
| Impact | Plausible user/search effect without promising rankings or traffic. |
| Cause | Confirmed only when evidence identifies it; otherwise label as a hypothesis. |
| Correction | Smallest context-appropriate action and dependencies. |
| Validation | Observable pass condition and post-fix procedure. |
| References | Applicable official guidance and relevant skill reference. |

Order by severity, reach, confidence, dependency, and effort. Explain tradeoffs for decisions that depend on product policy, privacy, crawl capacity, or search-engine choice.

## 5. Audit closeout

Summarize scope and timestamp, methods and capabilities used, affected page types, highest-impact findings, inconclusive checks, and recommended next actions. Preserve raw evidence or report files when useful. Do not claim “fully audited,” a percentage score, rich-result eligibility, or indexing outcome from a partial check.
