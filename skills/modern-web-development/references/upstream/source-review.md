# Upstream source review

This file records what was inspected and how the upstream evidence informed this skill. The archived material is retrievable by file and is not loaded automatically.

## Counts and archive boundaries

The committed README in source snapshot 82b84eb enumerates 280 modern web platform feature entries and 210 published real-world developer use cases. The use-case links themselves count to 210. The repository's raw guides/ tree contains 256 guide.md files because it also contains discipline hubs and drafts outside the published list; the guide build and README generator distinguish those states. The packaged skill at commit 583b65a contains 215 Markdown guide files. These counts have different denominators and should not be presented as contradictory totals.

The complete upstream skill folder is preserved at modern-web-guidance/. The source repository's complete guides/ tree is preserved at source-guides/, including demos, negative demos, expectations, task prompts, graders, daily-grind/devtools-times target variants, and patch examples. source-snapshot-README.md preserves the feature catalog and published use-case index. Selected architecture, evaluation, search, scanner, and release documents are in source-docs/.

The source repository also contains an evaluation harness, CLI, dashboards, build scripts, generated embedding tables, and large base applications. Those implementation details were inspected and summarized below rather than copied wholesale: they are coupled to the upstream repository, credentials, package graph, and runner environment. The 60 MB devtools-times fixture is particularly product-specific. The user-facing skill stays independent and its evaluations use behavior-based criteria.

## Search and progressive retrieval

Upstream exposes search and retrieve separately. Search accepts a short capability-oriented query and returns guide identifiers plus concise descriptions; retrieve fetches the full guide by stable identifier. Source code uses hybrid retrieval: static asymmetric dense embeddings rank relevant guide chunks, BM25 preserves exact lexical matches, and reciprocal-rank fusion combines their order. The dense corpus is chunked and its generated vectors are versioned/cached at build time. This yields on-demand knowledge retrieval without loading the entire guide set into every task.

This skill preserves the same operational idea without requiring the upstream executable: start from the task and repository, search relevant local references by name or terms with rg, then read only the matching guide/workflow. The optional upstream CLI may improve semantic search on a live internet-connected setup; it is not an installation requirement or authority on a project's browser policy.

## Baseline and feature data

The source build depends on Web Features and MDN BCD plus WebRef, caniuse-lite, and mdn-data. Its Baseline command resolves feature identifiers and current compatibility data; it does not establish product-specific support. This skill adopts dynamic queries and specific browser targets rather than copying a fixed support table. @supports and runtime feature detection are enhancement gates. Secure-context, permissions, OS, embedded WebView, assistive-technology, and hardware constraints need separate checks.

## Legacy scanner

The upstream legacy scanner uses fast-token prefilters and deterministic candidates across JavaScript/TypeScript AST (ts-morph), HTML/JSX structure (LinkeDOM plus TypeScript AST traversal), CSS syntax (cssomnom), package manifests/dependencies, and extracted single-file components. Rule guards, context slicing, file filters, per-file error isolation, and scan-limit diagnostics affect how findings are produced. Findings include a context slice and keepWhen/dropWhen verifier rubric. Its own docs make clear that it ships only a curated subset of guide rules (about 20% in the analyzed scanner README). Candidate matches need human or agent verification against context, current project intent, existing fallbacks, behavior, and measurable payoff. A zero-result scan is not proof that a repository is modern.

This standalone skill does not bundle the mature scanner or impersonate its coverage. For a broad modernization, use the optional upstream command only if available, then verify each candidate and validate the edited outcome. For a named component or feature, inspect that target directly instead of running a repository-wide scanner.

## Development and behavioral evaluation policies

The source project separates use-case triage, self-contained guide/demo/expectation authoring, and behavioral evaluation. Tasks describe user outcomes rather than naming the API under test. Playwright graders combine static source/AST checks with browser observations of rendering, computed style, DOM state, keyboard/focus behavior, and accessibility semantics. The harness calibrates graders against several golden patches that must pass and an untouched baseline that should fail the added requirements; held-out cases reduce grader overfitting. Checks should exercise outcomes and accept alternative implementations when they meet the behavior contract.

The source harness includes four base apps: the static `daily-grind` and `cards-app` fixtures served through `statikk`, an `empty-app` fixture, and `devtools-times`, a roughly 60 MB Astro/React/Tailwind application used for realistic multi-file changes. The published use-case corpus targets `daily-grind` and `devtools-times`. The full fixture tree is preserved with source guides where applicable. The large, app-specific `devtools-times` application is not duplicated as a general skill dependency.

The public evaluation site documents paired runs with and without the upstream skill and warns that automated accessibility checks cover only a subset of WCAG. This skill adopts the method, not upstream scores: its 18 scenarios are proposed targets with explicit observable criteria, and no performance or A/B result is claimed here.

## Tools and dependencies observed

The modern-web-guidance package provides install, search, retrieve, feature-gating, and legacy-scan capabilities. Baseline status lookup is available in the source repository's developer CLI and Web Baseline authoring skill; it is not a requirement of the packaged upstream search CLI. The source repository also contains a gd authoring/evaluation CLI, a hybrid RAG pipeline, scanner modules and unit tests, Playwright graders, dashboard, and build/publish pipeline.

At the analyzed source commit, package metadata declares Node.js >=22.18.0 and pnpm 10.30.3. The repository scripts cover guide/catalog builds and distribution, Baseline status, type checking/lint/unit tests, Playwright dashboard E2E, RAG benchmarks, legacy-scan publication, isolated agent suites/smoke tests, grader generation/runs, and guide authoring. Notable dependencies include Playwright 1.58.2, TypeScript 5.9.3, ts-morph 27.0.2, linkedom 0.18.12, cssomnom 0.1.11, @mdn/browser-compat-data 8.1.10, and web-features 3.48.0. Runtime packages also include WebRef/MDN data, Hugging Face Transformers for retrieval/embeddings, and cloud storage/auth clients; authoring/evaluation adds model-agent CLIs, esbuild, and lint/test tools. Some evaluation runs require authenticated cloud/model providers and specific external agent installations. The scripts and package graph were inspected and classified, but the upstream repository build/evaluation pipeline is not part of this independent skill. None is bundled or required here. The local scripts use Python's standard library only.

## Policies considered

The source AGENTS.md and 13 project skills govern Google's issue/PR workflow, guide authorship, coding conventions, eval generation, and source maintenance. Relevant portable practices are captured in our workflows and evaluation methodology. Project-specific CLA/PR gates, internal issue links, release credentials, telemetry, agent setup, and upstream category ownership are not imported. The source policies/modern-web-guidance.toml is a plan-mode shell-command approval rule for its own CLI; it is not a web-platform compatibility policy.

## License review

Both upstream repositories declare Apache License 2.0. No separate root NOTICE file was present in the analyzed commits. The archived guide corpus retains source paths and original Markdown, HTML, test expectations, and grader attribution/context. This skill carries the Apache 2.0 license and an attribution notice. No third-party standard prose was copied.

