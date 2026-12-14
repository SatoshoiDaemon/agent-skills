# Modernization, discovery, and maintenance

Modernization is a behavior-preserving investigation. Newer syntax is not automatically better, and a legacy pattern can be intentional for compatibility, rendering, accessibility, or architecture.

## Discover and retrieve guidance

Start with this skill's capability matrix, then search only likely references. Use repository search such as:

    rg -n "Popover|anchor positioning|focus restoration" references/

The archived upstream catalog offers an optional live semantic search/retrieval CLI for environments with Node.js and network access. Install/run it only when that value justifies adding an ephemeral external command:

    npx -y modern-web-guidance@latest search "accessible modal dialog"
    npx -y modern-web-guidance@latest retrieve "<guide-id>"

Use the current upstream CLI help for exact flags and output format. Search one capability at a time, inspect descriptions, retrieve only matched guide IDs, and adapt vanilla examples to existing architecture. Search results and upstream guidance do not establish the product's browser policy. The skill works offline without this CLI.

The upstream source checkout also defines a developer command, gd baselinestatus <query>, backed by its locked Web Features/BCD dependencies. It is not part of the packaged Modern Web Guidance runtime CLI; use it only in a configured source checkout. For ordinary work, query current official Web Features and BCD data or use the project-approved compatibility tooling.

## Broad legacy scan

For an explicitly broad modernization, the upstream optional legacy-scan can identify candidate patterns in JavaScript/TypeScript, HTML/JSX, CSS, and package manifests. The upstream tool documents a curated rule subset, not a complete audit. Do not run a repository scan for a named component or small feature request.

For each finding, inspect the enclosing code, callers, guards, version policy, vendored dependencies, and expected behavior. Apply the rule's keep/drop rubric if present. Decide whether the candidate is actually obsolete and whether the proposed replacement improves the product. Scanner output is not a confirmed defect; no findings is not proof that all code is current. Preserve unrelated code and existing correct fallbacks.

## Safe migration sequence

1. Establish current behavior, callers, metrics, browser policy, and tests.
2. Identify one bounded pattern and its modern alternative. Read the focused source guide and current compatibility data.
3. Write down behavior and risks to preserve, including focus, history, error, offline, and older-browser paths.
4. Make the smallest reversible change. Keep a fallback if the target matrix needs it.
5. Run relevant unit/integration/browser tests and compare old/new behavior at target browsers. Measure performance changes rather than inferring them from the API choice.
6. Remove old code only after its role, guard, and downstream consumers are accounted for. Roll back or narrow scope if required behavior regresses.

## Refreshing this skill

1. Record the new upstream commit IDs and commit dates; clone into a temporary directory and inspect licenses/notices before copying.
2. Compare commits with the recorded snapshot using git diff --stat and content diffs. Review new, removed, renamed, drafted, and gated guides separately.
3. Recompute README feature/use-case counts and raw guide/evaluation inventories. Compare against references/upstream/manifest.json and inspect discrepancies; published totals and authored-file totals can differ.
4. Recheck Web Features, BCD, WebRef, caniuse-lite, and Browserslist versions. Record their resolved versions and verification date; do not treat the old snapshot as current support data.
5. Recheck volatile, origin-trial, vendor-only, deprecated, or blocked feature statuses. Keep gated material discoverable but do not make it a default recommendation.
6. Preserve relevant new guide and evaluation directories with their path/license context. Explain exclusions such as project-specific policies or test harness dependencies.
7. Update references/sources.md, source-review.md, the capability matrix, inventory manifest, guide inventory CSV, affected topical references, and CHANGELOG.md.
8. Run the manifest builder, guide inventory builder, structural validator, and script unit tests. Run browser/evaluation suites only in a configured environment; report unavailable engines and distinguish results from upstream metrics.
9. Review all new claims for source/date and ensure links resolve. Commit the snapshot only after attribution, tests, and change notes are consistent.

