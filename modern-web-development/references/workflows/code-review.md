# Workflow: code review

## 1. Information needed
Inspect the diff, task acceptance criteria, supported browser policy, expected deployment, test evidence, and known risk areas.

## 2. Initial inspection
Read affected call sites and related component/API contracts. Check rendering boundaries, browser globals, build target, dependencies, CSP/permissions, accessibility, cleanup, and data lifecycle. Look for existing fallbacks and test coverage.

## 3. References to load
Use capability-matrix.md to select topic references. Load compatibility.md, accessibility.md, performance.md, or web-security.md when the diff touches those areas. Consult official documentation for changing API/framework behavior.

## 4. Decision criteria
Report actionable findings by concrete consequence and severity. Prioritize correctness, unsupported target behavior, data/security exposure, keyboard/focus failures, and regressions over style preference. Accept alternate implementations that satisfy the behavior contract. Flag unmeasured performance claims and broad dependencies without a demonstrated need.

## 5. Implementation
If the user asked for fixes as well as review, apply narrow fixes and preserve the existing architecture. Do not rewrite unrelated components or treat lint style as a browser defect.

## 6. Validation
Run relevant existing tests/build and browser scenarios. Reproduce findings where possible and check supported and unsupported branches. Note tests not run and why.

## 7. Limits and completion
Finish with findings ordered by severity, file/line, evidence, and concise remediation. If no actionable defects are found, say so with review scope and tests. Do not claim full security, accessibility, or compatibility certification from a source-only review.

