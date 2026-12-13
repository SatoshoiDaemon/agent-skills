# Built-in browser AI

Browser-provided AI is a rapidly changing and often vendor-specific capability. The upstream guide set includes Language Detection, Translator, Summarizer, LanguageModel and Prompt API guidance. Preserve those guides at references/upstream/modern-web-guidance/guides/built-in-ai/ and source-guides/built-in-ai/.

## Classify before adoption

For each API, check the standards proposal and current Web Features/BCD state, official browser documentation, origin-trial/developer-preview status, supported browser and OS, hardware/storage/network requirements, language/model availability, permission policy, secure context, and user activation. An API exposed in one Chromium version is not interoperable browser support. Distinguish stable web-facing APIs from extension-only APIs, experiments, flags, and draft explainers.

Feature-detect the constructor and required methods, then await the API's availability/readiness result. Model availability can be downloadable, downloading, unavailable, or fail after detection. Show progress and let users cancel or choose another path. Do not make model download block the primary task.

## Product and privacy design

Language Detection can route text to a language-specific experience; Translator can translate selected text; Summarizer can condense content; LanguageModel/Prompt APIs can generate responses. Use each only where a browser-side model's capability, quality, language coverage, and latency meet the need. Compare with a deterministic implementation or remote service under the product's privacy, reliability, and hardware constraints.

Local inference may avoid transmitting prompt content to a remote service, but verify the specific implementation's data flow, model download, telemetry, enterprise controls, and persistence. A local model may be removed, unavailable on a device, or updated by the browser. Do not promise offline/privacy guarantees without validating the current provider documentation and user environment.

Treat all generated content as untrusted. Sanitize before HTML insertion, label generated text, retain user review for consequential actions, and do not allow a model response to authorize a transaction or bypass normal policy. Consider prompt injection from page/user content, hallucination, bias, language mismatch, and accessibility of streaming output.

## Streaming, fallback, and validation

Use streaming only when incremental output improves the interaction and the API supports it; provide status announcements without flooding live regions. Cancel sessions and generation when the user leaves or changes input. Bound prompt and output size. Keep a useful fallback when the API, model, language, device, or permission is unavailable: user-triggered server processing, a simpler non-AI feature, or a clear unavailable state.

The official Chrome built-in AI documentation was checked 2026-12-13 and shows that API availability and hardware requirements differ by API, OS, mobile, and WebView. Recheck https://developer.chrome.com/docs/ai/built-in-apis, https://developer.chrome.com/docs/ai/get-started, and the specific API page before each use. These Chrome docs do not establish cross-browser interoperability.

