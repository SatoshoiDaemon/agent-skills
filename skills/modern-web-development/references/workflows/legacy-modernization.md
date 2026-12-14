# Workflow: legacy modernization

## 1. Information needed
Determine whether the request is a broad modernization or a named feature. Capture supported browsers, intended behavior, known regressions, security constraints, and allowed dependency/payload changes.

## 2. Initial inspection
Establish the current behavior and locate relevant call sites, tests, guards, fallbacks, dependencies, and ownership. Review repository history or telemetry if available. Do not infer that old-looking code is unused or harmful.

## 3. References to load
Read modernization.md and compatibility.md, then retrieve the focused upstream guide and relevant topic reference. Use the optional upstream legacy scanner only for a broad audit when available. Load performance, accessibility, security, or rendering references if the candidate affects those contracts.

## 4. Decision criteria
Verify each scanner/search candidate against its surrounding code. Keep it when it is a deliberate fallback, required behavior, vendor integration, or the proposed replacement has no evidence of benefit. Modernize only where support, functionality, complexity, or measured behavior improves. A scanner's curated coverage is incomplete.

## 5. Implementation
Change one behavior at a time. Preserve observable output, keyboard/focus, URL/history, form semantics, error handling, and browser fallbacks. Avoid mass rewrites and do not add a dependency to replace a tiny, well-understood primitive.

## 6. Validation
Run focused tests and target browser flows before and after. Add a regression test for the behavior that motivated the migration. Re-run the candidate search/scanner, but review persistent matches because valid fallbacks may still match. Measure performance changes under equivalent conditions.

## 7. Limits and completion
Complete when verified targets are modernized, required behavior and support remain intact, and regression evidence passes. Report findings dropped as false positives and residual candidates. Never force a zero scanner count by deleting safe fallbacks or changing scanner rules.

