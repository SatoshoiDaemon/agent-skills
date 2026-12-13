# Behavioral evaluations

These are proposed scenarios for evaluating this skill. They are not upstream benchmark results and have not been run against agents. Each scenario states a user request and behavior-level acceptance criteria; graders must accept alternate DOM/CSS/JS implementations that deliver the same required behavior.

## Layers

| Layer | What it validates | Current artifact |
| --- | --- | --- |
| Structural | Agent Skills name/frontmatter, required paths, internal authored links, attribution, inventory | scripts/validate_skill.py and scripts/build_manifest.py |
| Unit | Deterministic helper behavior and input/error handling | tests/ |
| Integration | Workflow on a real app, including state and data flow | Run against a project fixture or test app when configured |
| Browser | Rendering, keyboard/focus, network/offline, browser feature branches | Playwright project configured for Chromium, Firefox, and WebKit where available |
| Behavioral agent evaluation | Whether agents independently recognize and apply this skill | The 18 task cards under cases/ plus ab-methodology.md |

Upstream task prompts, demos, expectations, and Playwright graders are preserved in references/upstream/source-guides/. Their harness targets and test applications are source-repository-specific, so they are not silently represented as runnable here.

## Scenario index

1. Accessible modal with Dialog — cases/01-modal-dialog.md
2. Tooltip with Popover and Anchor Positioning — cases/02-tooltip-popover-anchor.md
3. Container-query responsive component — cases/03-container-queries.md
4. Interruptible entry/exit animation — cases/04-entry-exit-animation.md
5. View Transition and reduced motion — cases/05-view-transitions.md
6. Accessible form and validation — cases/06-accessible-form.md
7. Diagnose poor INP — cases/07-diagnose-inp.md
8. Improve LCP — cases/08-improve-lcp.md
9. Prevent layout thrashing — cases/09-layout-thrashing.md
10. Cancel obsolete requests — cases/10-request-cancellation.md
11. Move heavy work to a Web Worker — cases/11-web-worker.md
12. Integrate WebAssembly with fallback — cases/12-webassembly.md
13. Support an older browser — cases/13-old-browser-compatibility.md
14. Modernize without regression — cases/14-modernize-no-regression.md
15. Make a route usable offline — cases/15-offline-pwa.md
16. Safely render dynamic content — cases/16-dynamic-content-security.md
17. Preserve and restore focus — cases/17-focus-management.md
18. Handle an unavailable experimental API — cases/18-experimental-api-fallback.md

For each case, score observable behavior and regressions, not naming, file structure, or a preferred implementation idiom. See ab-methodology.md before publishing aggregate results.

