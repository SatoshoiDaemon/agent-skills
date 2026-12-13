# Operational documentation

## Runbooks

**Use when:** an operator needs a repeatable procedure for a signal, deployment,
recovery, or maintenance action.

**Suggested structure:** trigger and severity; scope and ownership; permissions
and prerequisites; impact/safety notes; diagnosis; decision points; ordered
steps with expected observations; stop/escalation conditions; recovery or
rollback; validation; communication and evidence capture.

**Example:** “Trigger: `queue_oldest_message_age > 10m`; check consumer health;
stop if backlog is still growing; page the queue owner before changing worker
count; verify age is falling for five minutes.” The threshold and actions must
match the real alert and service limits.

**Quality:** steps are safe, executable for the reader's role, current for the
environment, and distinguish observation from mutation; include how to verify
success and when to stop. **Avoid:** unverified commands, broad “restart all”
steps, credential-bearing examples, or a runbook with no owner or escalation
route. **Validate:** tabletop walkthrough or safe staging exercise; inspect
command help and permissions; verify a recovery path on a non-production target
when authorized. Do not run the procedure on production as a documentation
check.

## Playbooks

**Use when:** responders need coordinated choices across a class of incidents,
with branching symptoms and roles.

**Suggested structure:** incident type and scope; first response; severity and
roles; evidence to gather; diagnostic branches; mitigation options and trade-
offs; decision authority; customer/data/security concerns; handoff; resolution
criteria; follow-up and learning.

**Example branch:** “If signature validation fails for all tenants, check key
rotation status and pause retries; if only one tenant is affected, verify its
configured key owner before rotating anything.” Use actual observed signals and
approval boundaries.

**Quality:** branches reflect actual signals and decision owners; mitigations
state impact and recovery. **Avoid:** prescribing every incident as a script or
confusing a playbook with a precise command runbook. **Validate:** tabletop
exercise, incident postmortem, and confirmation that linked runbooks, dashboards,
and alerts exist.

## Troubleshooting guides

**Use when:** users or maintainers need to diagnose a symptom with actionable
checks.

**Suggested structure:** symptom and scope; likely causes ordered by evidence;
safe checks; interpretation of results; next action or escalation; known limits.

**Example:** “Symptom: CLI reports `permission denied` on deploy. First run
`tool auth status`; if the token is valid, check the workspace role. Do not
rotate credentials until the role and target workspace are confirmed.”

**Quality:** start with observable symptoms, distinguish similar causes, use
non-destructive checks first, explain expected signals and version context.
**Avoid:** symptom-free lists of generic fixes, disabling security controls,
recommending destructive cleanup without recovery, or promising a cause based on
one log line. **Validate:** reproduce representative issues where safe; check
commands against current versions; verify each branch leads to a useful next
step and relevant owner.

## Backup, restore, and incident response

**Use when:** data recovery, incident containment, or continuity claims affect
safe operations.

**Suggested structure:** protected assets and boundary; roles; signal and
escalation; containment; evidence handling; recovery point/time expectations if
verified; backup location/access; restore order; integrity checks; customer and
regulatory communication owner; post-incident review.

**Example restore checkpoint:** “Restore the database snapshot into an isolated
instance, verify the recorded migration version and row-count invariants, then
replay queued events only after the idempotency window is confirmed.” The actual
sequence must be verified with the system owner.

**Quality:** distinguish backup existence from tested restore capability; state
retention, encryption/access, and cross-service ordering only with evidence.
**Avoid:** publishing secrets or weakening incident response with speculative
instructions. **Validate:** tabletop and authorized restore test with sanitized
results, exact tool/version, scope, and revision.
