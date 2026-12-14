# Test data, flakiness, and determinism

## Test data engineering

Use the smallest data set that proves a specific rule. Prefer factories/builders with explicit meaningful defaults and unique IDs. Keep giant shared fixtures out of unrelated tests. Preserve referential integrity and vary realistic distributions for load, search, query-plan or capacity tests.

Generate synthetic records for privacy-sensitive testing. Do not copy personal production data when synthetic data can test the behavior. If sanitized production-like data is essential, document authorization, redaction, retention and access boundaries.

Use seeded randomness for repeatability, but retain enough variation in scheduled property/fuzz runs to explore beyond one seed. Fixtures should not silently depend on global sequence state.

## Sources of flakes

- Wall-clock time, daylight-saving transitions, locale and timezone.
- Unseeded randomness or unstable generated IDs.
- Test order, shared database rows, global process state or leaked environment variables.
- Parallel execution, resource contention, ports and shared temp files.
- Network or external-service availability and test-account state.
- Unawaited async work, missing rejection assertions, event-loop timing and arbitrary sleeps.
- Incomplete cleanup, transaction assumptions, browser animation, fonts and rendering.

## Diagnose and fix

1. Preserve the failing command, commit, seed, worker count, environment and raw logs/artifacts.
2. Reproduce in isolation and with randomized order or parallelism only when safe.
3. Categorize the failure: product defect, race, test flake, infrastructure outage, timeout budget or unsupported environment.
4. Replace uncontrolled time/randomness with a fake clock or seeded generator; give each test unique state; await observable conditions; isolate resources.
5. Re-run the same reproducer, then relevant serial and parallel suites. Check that the correction does not hide a real race.
6. If quarantined, assign an owner, issue, impact, deadline and reintegration criteria. Do not leave quarantines unbounded.

Retries may help gather evidence but can hide instability or genuine intermittent defects. Keep retry counts visible and separate first-run failures from retry-passed outcomes. Do not convert a flaky test into permanent green status by increasing timeout without identifying the cause.
