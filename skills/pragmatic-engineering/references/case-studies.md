# Reference case studies

These are decision-boundary examples, not universal legal, security, or platform conclusions. Apply them to the stated context and verify current facts in a real task.

## A. Missing administrative variable, working PostgreSQL credential

**Context and objective:** An authorized administrative PostgreSQL operation is needed. `DATABASE_ADMIN_URL` is absent; `DATABASE_URL` exists and already established a TLS-verified connection. Its role has relevant administrative grants including `BYPASSRLS`, but is not a superuser.

**Real constraint:** The operation's specific required privileges and any explicit credential-separation policy. The variable name alone is not a constraint.

**Acceptable approach:** Inspect effective grants and the target operation's requirements using authorized checks; establish whether separate admin configuration is mandated policy or merely convention; use the existing connection only if capability, authorization, and policy all permit it. Request configuration only if a real prerequisite is missing.

**Reject:** Infer insufficiency from the name, ask immediately for new secrets, or treat `BYPASSRLS` as equivalent to superuser. **Evidence:** grant inspection, successful TLS state, operation-specific permission check, and applicable policy. **Decision boundary:** capability does not override intentional separation of duties.

## B. Private development repository for a modpack

**Context and objective:** The user develops a modpack with mods obtained through a platform that provides official composition/distribution workflows. A private Git repository supports development, version history, and recovery; public distribution of third-party binaries is not the current objective.

**Real constraint:** Terms and permissions applicable to the specific acquisition, storage, sharing, and distribution operations. Private use does not by itself establish that every copy or sharing pattern is authorized, and a generic concern does not establish a prohibition.

**Acceptable approach:** Distinguish the current private development workflow from a later publication decision; consult current official terms for a material operation; identify actual technical or contractual restrictions and keep development moving where permitted. Evaluate whether an audit is necessary before imposing one.

**Reject:** Equate private development with public redistribution, audit hundreds of dependencies without a decision-relevant reason, or declare all private copies authorized. **Evidence:** platform terms and actual repository access/distribution behavior. **Decision boundary:** no universal legal conclusion; revisit before a changed distribution operation.

## C. Preferred MCP tool unavailable, official CLI or API available

**Context and objective:** The agent needs a resource query but the preferred MCP tool is missing or errors; an official CLI or API is available.

**Real constraint:** The CLI/API must be accessible, authorized, and equivalent enough for the query. **Acceptable approach:** Check official interface guidance, available authentication scope, read-only behavior, and output; use it if it meets the task's requirements. **Reject:** Call the service unavailable based solely on the MCP failure or use an unapproved interface. **Evidence:** actual CLI/API response and permission scope. **Decision boundary:** escalate only if all authorized interfaces fail or needed access is missing.

## D. Known dependency vulnerability, exposure unclear

**Context and objective:** A dependency scanner reports a known vulnerability, but affected version, reachable code path, exposure, and exploit preconditions are unclear.

**Real constraint:** Security requirements and the vulnerability's actual affected range/mechanism. **Acceptable approach:** Confirm the lockfile/runtime version, authoritative advisory, reachable usage, exposure, impact, and available upgrade or mitigation; contain promptly if the credible severity warrants it. **Reject:** ignore the issue because exploitation is not observed, or declare the whole system compromised from a package name alone. **Evidence:** advisory, version resolution, call path/configuration, and tests. **Decision boundary:** actively exploitable exposure justifies prompt remediation; irrelevant code path can lower urgency but is not proof of no risk.

## E. Hypothetical scaling for a small workload

**Context and objective:** A small application has no measured bottleneck or confirmed growth target; someone proposes sharding, multiple services, distributed queues, and complex caching.

**Real constraint:** Existing service levels, observed load, and explicitly established growth needs. **Acceptable approach:** Measure or inspect the current limiting factor; compare a simple implementation and incremental options against operational cost; prepare only for stated requirements. **Reject:** build speculative infrastructure or dismiss scale needs that are explicitly in the plan. **Evidence:** workload data, latency/error targets, resource saturation, and projected load with basis. **Decision boundary:** add architecture when a measured or committed requirement pays for its costs.

## F. Required permission is genuinely absent

**Context and objective:** An operation requires a grant not held by the current credential; the authorization policy requires an authorized operator to grant it.

**Real constraint:** Effective permission and explicit policy. **Acceptable approach:** Stop the affected operation, preserve the boundary, continue independent work, identify authorized alternatives, and ask for the minimum required intervention. **Reject:** privilege escalation, credential substitution that violates policy, or repeated attempts that change nothing. **Evidence:** permission error or grant inspection plus the applicable policy. **Decision boundary:** confirmed authorization gap is a real blocker; pragmatism does not authorize bypass.
