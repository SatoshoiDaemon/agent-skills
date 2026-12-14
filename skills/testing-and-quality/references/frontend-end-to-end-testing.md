# Frontend and end-to-end testing

Verify what users can observe and do. Testing Library encourages interaction through accessible DOM semantics; Playwright provides real-browser isolation and user-visible locators. A DOM simulation and a browser test have different capabilities.

## Component and user-centric cases

- Query by role and accessible name first, then label or visible text when appropriate. A CSS class or component instance is usually an implementation detail.
- Interact through keyboard, pointer and form behavior when those behaviors matter; assert visible output, focus, validation and navigation.
- Cover loading, empty, success, error, optimistic update rollback, expired session and network failure states.
- Test responsive breakpoints and cross-browser behavior according to supported product targets, not every theoretical combination.
- Include accessible name, keyboard reachability, focus order and announcement behavior for critical interactions. Automated accessibility checks are partial evidence; they do not replace keyboard and assistive-technology review.

## Browser automation

Prefer stable roles, labels and explicit test IDs where semantics are unavailable. Use Playwright's auto-waiting and assertions tied to an observable condition. Avoid arbitrary sleeps, brittle DOM paths, hidden React internals and large snapshots of the entire page.

Create isolated browser contexts and unique server-side data per test. Reset authentication and storage through fixtures. Keep critical user journeys concise and assert that the user-visible outcome matches the persisted state where the system's guarantee depends on persistence.

Test authentication, authorization and session expiry at the server boundary as well as the UI. Hiding a button does not protect an API.

## Visual regression

Use screenshots for stable, intentionally visual regions. Control browser version, fonts, locale, timezone, viewport, animations, color scheme and test data. Review diffs rather than blindly updating baselines. Pixel snapshots can be noisy or mask semantic defects and cannot replace accessible behavior assertions.

## E2E scope

Keep E2E tests for a small set of high-value journeys: sign in, primary business transaction, permission boundary, and recovery or critical error flow as appropriate. A passing browser flow does not prove every API branch, database constraint or provider contract. Pair it with focused lower-level tests.
