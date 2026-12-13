# Regression workflow

Use before and after a code change, deployment, content migration, framework upgrade, or SEO incident.

## Baseline

Capture the same representative routes, page types, locale/device, build state, and measurement source before and after. Where possible, retain source/build revision, timestamp, response status and redirect chain, raw HTML, rendered DOM, headers, metadata, canonicals, robots directives, hreflang set, JSON-LD, sitemap URL set, internal-link sample, and performance evidence. Never compare lab metrics to field metrics as if they were the same series.

For local static artifacts, run `scripts/audit_static_site.py` against both builds and retain the JSON output. Compare reports with `scripts/compare_reports.py baseline.json current.json`. The comparer reports changes to detected findings only; absence of a finding is not proof that a route is indexed or correct.

In CI, run the audit after the production build and use a reviewed baseline or a policy threshold:

```sh
python3 technical-seo/scripts/audit_static_site.py ./build \
  --base-url https://www.example.com --assume-public \
  > technical-seo-audit.json
python3 technical-seo/scripts/compare_reports.py baseline.json technical-seo-audit.json \
  --fail-on-new
```

Choose the threshold with the owning team, exclude private/non-indexable artifacts from a public-only root, and review failures rather than treating every warning as a release blocker. The example checks only the generated artifact; it does not gate live redirects, rendering, or field metrics.

## Compare and verify

- Confirm that both reports cover the same route population and auditor version.
- Separate newly introduced findings, resolved findings, and changed severity/evidence.
- Review expected changes such as a deliberate `noindex`, route move, content retirement, or locale change against the release plan.
- Check redirects, canonical targets, sitemap membership, links, robots rules, structured data, and private/public behavior as one change set.
- Run existing tests and relevant build checks. For live performance, compare like-for-like lab runs and CrUX/other field windows separately. Field data may lag deployment and may not exist for small samples.
- Treat changes outside the sample as unknown. Expand sampling when a shared template, routing rule, or rendering strategy changed.

Do not turn a raw difference count into a risk score. Explain impact, breadth, confidence, and whether the change is expected.
