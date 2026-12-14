# Experiment: security under partial failure

## Question

Do authorization, identity, key, cache, queue and audit controls preserve denial and integrity when a dependency times out, returns stale state or becomes partially available?

## Reproducible procedure

1. Use isolated local service stubs and synthetic identities/resources.
2. Define the protected operation, current authority source, stale/fresh bounds, expected fallback and forbidden side effect.
3. Inject timeout, connection reset, stale replica, corrupt cache, duplicate event, delayed revocation and retry-after-commit.
4. Repeat across service instances and compare policy/configuration versions.
5. Record whether the action is denied, deferred, or safely degraded; inspect persisted state and emitted sanitized events.

The [`authorization_failure_demo.py`](../labs/experiments/authorization_failure_demo.py) is a rule illustration only. A real result requires the application's deployed consistency and failure topology.
