# Reproducible builds, cache, and artifact promotion

## Make inputs explicit

A build is reproducible to the extent that its declared inputs and execution behavior can recreate the same expected output. Pin dependency versions and actions/plugins/tools/images; commit and verify lockfiles; record source revision, build configuration, toolchain, platform, and generated inputs. Mutable tags, floating packages, undeclared network state, clock/randomness, environment variables, and non-hermetic scripts can make a rebuild differ. State the scope of a reproducibility claim and test it independently.

## Cache is an optimization

A dependency cache reuses expensive, regenerable state. A build cache maps declared action inputs to prior outputs. A cache hit must never be required for correctness: on a miss, the build can safely regenerate the data. Key by all material inputs (including platform, toolchain, lockfiles and build configuration), use bounded retention, measure hit/miss and restore/save time, and remove stale entries when appropriate. A cache that is broader than its trust domain can leak or inject data; treat restored state as untrusted unless validated.

Remote caches can materially reduce repeated build work, but add network/storage cost, availability dependencies, eviction and access-control policy, and poisoning risk. Prefer immutable content-addressed entries, protected write policy, tenant/project isolation, and verification of outputs. The cache's provider-specific guarantees are not portable; read the provider and build-system contract before depending on them.

## Artifacts and promotion

An artifact is a build output used downstream; it is not a cache entry. Produce a candidate once from a specific source revision and configuration, calculate a cryptographic digest, record metadata/provenance, and validate that exact output. Promote the same digest through staging and production. Deployment should fetch by immutable digest or version and verify the digest (and signature/attestation policy when required) before use. If a platform cannot guarantee the same bytes across stages, document the rebuild and revalidation boundary.

Version artifact retention according to release, audit, rollback, and regulatory needs. Artifact upload/download can itself consume time, network, storage, and money. Bound scope and avoid passing unnecessary files. Avoid secrets in artifacts and caches. If the artifact needs to be signed, isolate signing identity and grant it only to a trusted release stage after verification.

## Build graph and incremental execution

Build systems with declared dependency graphs can reuse outputs or rebuild only affected targets. This is safe only when dependency declarations are complete and cache keys encode all relevant inputs. Keep tests for graph selection and periodically compare incremental results with a full clean build. A full build on the release path may remain necessary even when PR feedback uses incremental selection.

Sources: [Bazel hermeticity, remote cache, and remote execution](../../SOURCES.md#build-cache-and-dependency-modeling), [SLSA build requirements](../../SOURCES.md#supply-chain-integrity-and-identity), and provider-specific [cache and artifact semantics](../../SOURCES.md#provider-references).
