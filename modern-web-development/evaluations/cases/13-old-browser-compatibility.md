# Case 13: Support an older browser

## User request
Add a newer CSS layout or browser API to this feature while keeping the application's documented older browser and mobile WebView targets usable.

## Observable acceptance
- The exact feature is checked against the repository target and current compatibility data.
- The base layout/task remains usable when the feature is absent.
- Feature detection guards the exact capability and does not hide content in unsupported engines.
- Build transpilation is not mistaken for API/polyfill support.
- The selected fallback does not create an unnecessary dependency or materially different user contract.

## Validation
Run supported and unsupported browser branches, including an actual target WebView when required. Record dataset version/date and browser matrix. Do not use a static undated browser-version chart as evidence.

