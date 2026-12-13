# Structured data

Structured data is machine-readable description of visible page entities. It can help search systems interpret content and may enable a supported search feature; it does not guarantee indexing, rich-result display, or ranking.

## Select a schema

1. Identify the page's primary visible entity and purpose.
2. Choose the narrowest accurate Schema.org type and properties that the content genuinely supports.
3. Separately confirm whether the target search engine currently supports a rich-result feature for that type.
4. Include only values that users can verify on the page or that are otherwise legitimately represented. Keep schema synchronized with the visible page and inventory state.

JSON-LD is often easiest to maintain when appropriate, but Microdata and RDFa are also machine-readable formats. Do not add markup simply to target a type, fabricate ratings/reviews/offers/authors, or hide claims in markup that users cannot see. Avoid assuming every Schema.org type maps to a Google rich result. Search feature lists and eligibility rules change; check current official guidance.

## Validation layers

- **Syntax:** valid JSON for JSON-LD, valid markup placement, and parseable structured content.
- **Vocabulary:** recognized `@context`, type, property, and value shape under Schema.org.
- **Semantic consistency:** entity, dates, prices, availability, identities, and claims match visible content and source data.
- **Feature eligibility:** required/recommended fields, page type, policy, and current engine support meet that engine's feature documentation.
- **Rendered availability:** the target crawler can access the markup in the delivered/rendered page.

These layers require different validators. A JSON parser proves only syntax. Schema.org vocabulary validity does not prove a Google rich result is supported. A rich-results test cannot prove the result will be shown. Record the exact tool, date, URL, result, and layer checked.

For e-commerce, validate real prices, currency, availability, variant identity, shipping/return claims, and feed parity. For organization, article, product, event, recipe, and other types, use the specific current policy. Preserve stable entity IDs and relations when appropriate; do not invent IDs to pass a validator.

Sources: [structured data introduction](https://developers.google.com/search/docs/appearance/structured-data/intro-structured-data), [general structured data policies](https://developers.google.com/search/docs/appearance/structured-data/sd-policies), [Google supported Search features](https://developers.google.com/search/docs/appearance/structured-data/search-gallery), and [Schema.org documentation](https://schema.org/docs/documents.html).
