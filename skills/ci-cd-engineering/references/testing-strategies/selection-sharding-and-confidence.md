# Test selection, sharding, and verification confidence

## Start with the claim a test supports

For each check, identify the property it protects, the environments and configurations it covers, its failure oracle, expected duration, flake/retry behavior, and required trust level. Order short, high-signal checks early when this helps stop expensive work on invalid changes. Keep mandatory checks required even when an optimization changes how they are scheduled.

Use a risk-based suite shape rather than assuming every repository needs every test tier:

- Unit and static checks provide fast local evidence for narrow properties.
- Integration/contract checks cover real component boundaries and configuration.
- End-to-end checks exercise critical flows and deployment behavior where lower-level checks cannot establish the guarantee.
- Security, compatibility, migration, platform, and release checks run at the cadence and trust boundary their threat/risk requires.

Coverage counts describe execution, not correctness. A selected suite must still preserve the required behavioral, security, and configuration coverage.

## Dependency-aware selection

Use explicit dependency metadata (workspace graph, build graph, package lockfiles, service ownership, generated code, infrastructure references) to map a change to affected tests. Test the selector itself with fixtures containing:

- leaf source changes and dependent components;
- shared libraries, generated code, schemas, root manifests, and global config;
- renames/deletions, merge-base changes, shallow clones, and cross-component imports;
- unknown paths and selector failures.

When selection is inconclusive, run the broader safe suite. For release/tag/security-sensitive paths, retain broad verification if narrowing coverage weakens an explicit guarantee. Monitor sampled full-suite comparisons to detect selectors that miss impacted tests.

## Sharding and parallel execution

Sharding reduces the maximum test-job duration when test time is the bottleneck and sufficient capacity is available. Balance shards using stable test identifiers and observed durations; detect tests that are omitted, repeated unintentionally, or fail to report timing. Include shard setup and resource contention in measurements. More shards can cost more total compute, consume queue slots, increase startup overhead, and worsen noisy-test diagnosis.

Set the shard count from a measured objective, such as a target job duration constrained by the cost ceiling. Re-evaluate after suite shape or runner type changes. Treat test retries as evidence of flakiness, not a correction to test semantics; expose initial failures and track retry rate.

## Cadence and trust boundaries

Do not equate “every commit” with “all possible analyses”, nor “scheduled” with “safe to omit from changes”. Select mandatory branch protection checks for immediate feedback and required pre-release/deploy checks. Periodic audits can discover newly published vulnerability data even when source did not change; schedule them at a stated response-latency objective and preserve a current baseline. Avoid duplicate continuous and scheduled scans that provide identical coverage without a reason.

Run untrusted contribution tests without deployment credentials and preferably on disposable, isolated compute. Re-run release verification on the exact release artifact/digest if the guarantee concerns release contents. Be explicit when tests differ by OS, architecture, feature configuration, secrets, integration dependencies, or attack surface: identical source does not prove identical conditions.

## Measure the right outcomes

Track selected tests, coverage rationale, pass/failure, retry/flaky rate, queue wait, consumed compute, billable usage, critical-path time, and escape/incident evidence. A faster partial test run is not an improvement if it reduces defect detection or creates misleading green status. Compare changes at the same source revision and configuration where possible.

See [DORA and primary test references](../../SOURCES.md#principles-delivery-and-measurement) and provider-specific sharding documentation in [`../../SOURCES.md`](../../SOURCES.md#provider-references).
