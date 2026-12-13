# AI Gateway and Cubic

Square Cloud's AI Gateway is an application integration for model-backed requests. Cubic is the provider's operational assistant/decision capability and appears as a fixed model in the current API. Treat them as related provider services with different workflows; do not use an AI completion as a substitute for checking actual infrastructure state.

## Interface and request model

The current REST base is https://api.squarecloud.app/v2/ai. Current documented operations include OpenAI-compatible chat completions and a typed decision endpoint. The documented model identifier is cubic; the structured decision model is cubic-decision. Current docs do not establish a general model-discovery endpoint; model is accepted for SDK compatibility and the service returns cubic (or cubic-decision for decisions). Do not invent model names. Verify request and response schemas against the live OpenAPI contract and current AI docs.

The chat interface supports text, streaming as OpenAI-style SSE, and up to 32 tool definitions. Messages accept text only, up to 500 per request; image, audio, and file inputs are rejected. reasoning_effort currently accepts none, minimal, low, medium, or high; reasoning tokens count inside the output limit and billing. max_completion_tokens takes precedence over legacy max_tokens, and the plan output ceiling is applied. Streaming clients must handle partial events, cancellation, disconnects, errors after partial output, and the terminal data: [DONE] event. Do not parse an unfinished stream as a complete answer.

Typed decisions accept the documented noul (yes/no), choice, and score question types and return typed values, probabilities, and confidence. A request can contain 1–16 named questions. Validate the response schema and confidence range before using the decision. Confidence is model-reported evidence, not a calibrated probability or authorization decision. Require deterministic validation for payments, destructive actions, secrets, access control, or safety-critical workflows.

## Credentials and application integration

Use an account API key or the credential type required by the current endpoint. Keep it in Square Cloud environment variables or a secret manager, scope it to the needed resource, and never send it to a browser or expose it in logs. Where clients need a browser-facing AI feature, proxy requests through an authenticated backend with per-user quotas and output limits.

Use a bounded timeout, concurrency semaphore, and retry policy. Retry only requests that are safe to repeat; a completed billable request may have succeeded despite a client timeout. Do not blindly resubmit a non-idempotent operation. On 429, honor Retry-After when present and reduce concurrency. On authentication or plan-entitlement errors, inspect key scope, plan, and billing rather than repeating the same call.

## Quotas, concurrency, and billing

Current docs describe plan-specific token ceilings, fair-use, context/output ceilings, concurrency, pacing, and UTC resets. At the retrieval baseline (2026-12-13): Standard 2.5M tokens/day, 10M/week, context 65,536, max output 6,144, 4 concurrent, 1-second pacing; Pro 5M/day, 20M/week, context 131,072, max output 8,192, 8 concurrent; Enterprise 10–20M/day, 40–80M/week, context 262,144, max output 12,288, 16 concurrent, with token ceilings based on plan size. Limits are shared between chat and typed decisions. Within current plan limits, the docs describe usage as included; Hobby has no Gateway access. After plan limits, prepaid credits may apply, followed by Enterprise-only pay-as-you-go if enabled. These are volatile entitlements, not guarantees. Verify the current AI Gateway page, account usage, and billing before capacity or cost planning.

Current docs state prepaid AI credit packs are valid for 90 days, shared with the dashboard AI assistant, and used after plan token limits are exhausted; the fair-use allowance still applies. Enterprise can enable pay-as-you-go after buying a credit pack, with a user-set spending cap and separate usage billing. Prices, caps, eligibility, country support, and invoice behavior are volatile. The supplied Dec 10 announcement reports expanded country availability, but that expansion was not independently verified. Do not promise eligibility; check current billing/account UI before purchase.

Track token usage, latency, concurrency, error codes, and billed usage from current account/API surfaces. Keep per-request identifiers and aggregated counts; do not log prompts or completions containing secrets or personal data by default.

## Cubic operational assistance

Use Cubic operational actions only through its documented supported interface. Read current AI decision/question types, confidence field, scopes, and permissions before use. Review decisions before executing infrastructure changes; the response is advisory data, not authorization. Cross-check recommendations against resource state and the current API contract.

## Production pattern

- Set explicit request and stream timeouts.
- Cap prompt and response sizes.
- Bound per-account and per-user concurrency.
- Add a queue only when traffic bursts exceed live quotas; do not create one for a low-volume direct call.
- Record safe metadata (model, duration, token counts, status, request ID), redact user content, and alert on quota/rate-limit trends.
- Define fallback behavior for quota exhaustion and provider incidents.
- Verify output types and confidence before downstream use.
- Re-check plan limits and model behavior after provider releases.

## Sources

- [AI Gateway API reference](https://docs.squarecloud.app/en/api-reference/ai-gateway.md)
- [JavaScript AI Gateway SDK](https://docs.squarecloud.app/en/sdks/js/ai.md)
- [Python AI Gateway SDK](https://docs.squarecloud.app/en/sdks/py/ai.md)
- [Go AI Gateway SDK](https://docs.squarecloud.app/en/sdks/go/ai.md)
- [API authentication](https://docs.squarecloud.app/en/api-reference/authentication.md)
- [Current OpenAPI contract](https://api.squarecloud.app/v2/openapi.json)
- [Official SDK releases](https://github.com/squarecloudofc)
