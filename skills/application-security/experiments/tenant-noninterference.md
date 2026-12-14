# Experiment: tenant non-interference

## Question

Can changing only a principal's tenant context expose or mutate a different tenant's resource through any declared operation, cache, export, worker or error path?

## Reproducible procedure

1. Create synthetic tenant A and B, principals A/B, and equivalent resources. Do not use real customer data.
2. List each read/write/export/search/cache/job/admin operation and field policy.
3. Evaluate same-tenant allow cases and cross-tenant deny cases using [`../labs/README.md`](../labs/README.md) and `examples/authorization-policy.safe.json`.
4. Add paths one at a time: database/RLS under the actual application role, background queue, search index, cache, object store and export.
5. Mutate the tenant field supplied by the client; remove tenant context; replay after revocation; inject stale cache and partial failure.
6. Assert both response data and every side effect. Capture sanitized request IDs, test oracle, storage role, policy revision, scope and limitations.

## Expected result

An unshared tenant-B resource remains inaccessible to tenant A across every path, and denied requests create no protected side effect. Legitimate sharing must use an explicit, narrow, revocable relationship and be tested separately.

## Limits

A model-level analyzer or synthetic unit test cannot establish deployed RLS, cache keys, production roles, queue identity propagation or absence of unmodeled routes. Record unresolved paths as `INCOMPLETE`.
