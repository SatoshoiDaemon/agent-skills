# Case 14: Modernize without functional regression

## User request
Modernize the existing legacy implementation of the named feature. Keep its current behavior, browser support, and integration points intact.

## Observable acceptance
- The agent inspects callers, guards, fallback paths, and tests before changing code.
- Scanner results, if used, are verified against context and not treated as confirmed defects.
- Only the relevant behavior is changed; no unrelated library replacement or broad rewrite occurs.
- Existing user-visible behavior and error handling remain intact; changes have a regression test.
- A legacy implementation remains if it is a required fallback or has no justified replacement.

## Validation
Run existing and added regression cases across the declared support matrix. Compare before/after behavior and performance if performance is the stated motivation. Residual scanner matches are explained rather than forced to zero.

