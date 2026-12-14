# Case 10: Cancel obsolete requests

## User request
A search box fetches results for each query. Ensure older requests do not waste work or replace results for a newer query.

## Observable acceptance
- Superseded requests are aborted where supported or ignored so stale responses cannot overwrite current results.
- Unmount/navigation cancels or safely detaches pending work.
- Abort is distinguished from an error; genuine failure still has a visible recovery path.
- Loading state corresponds to the current request and does not flicker from older completions.

## Validation
Use a controllable test server to make responses complete out of order, abort a request, reject the latest request, and unmount mid-flight. Verify result correctness and no unhandled rejection.

