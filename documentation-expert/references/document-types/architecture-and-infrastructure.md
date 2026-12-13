# Architecture and infrastructure documentation

## Architecture and domain boundaries

**Use when:** readers need to understand component responsibilities,
dependencies, data ownership, boundaries, or a material invariant.

**Suggested structure:** purpose and scope; system/context diagram; components
and owners; allowed dependencies and data flows; domain boundaries; key
invariants; failure and security boundaries; relevant decisions; links to code,
contracts, and runbooks; last verified revision when helpful.

**Example:** “The API validates tenant ownership before calling Billing; Billing
owns invoice state, while the API owns HTTP serialization.” A small context
diagram may show only those boundaries and the event flow between them.

**Quality:** diagrams answer a named question and have a text equivalent; each
boundary explains ownership and consequences; use current names and distinguish
design intent from implemented structure. **Avoid:** exhaustive class diagrams,
invented layers, diagrams that duplicate generated dependency graphs, or one
architecture document that becomes an unmaintainable catalog. **Validate:**
compare to package/module imports, deployment configuration, routes and data
flow; ask a reader to find ownership for a representative change; update only
relationships affected by the diff.

## Infrastructure and deployment architecture

**Use when:** deployment, dependencies, environments, trust zones, scaling, or
recovery shape affect delivery or operation.

**Suggested structure:** scope/environment; deployment units; networks and
trust boundaries; external dependencies; configuration and secret ownership;
deployment flow; stateful services/data; scaling/availability assumptions;
observability; backup/recovery; failure modes; owner and diagrams.

**Example:** a production diagram labels the web service, database, outbound
payment provider, and secret boundary, then links to the deployment and restore
runbooks. Use real topology only when it is verified and safe to publish.

**Quality:** identify region/provider/version where relevant; separate observed
topology from target design; include capacity/availability promises only when
measured or contracted; avoid exposing sensitive identifiers. **Avoid:** copying
ephemeral console output, publishing private network details, claiming high
availability without a verified mechanism, or keeping a diagram disconnected
from IaC. **Validate:** compare with IaC and current deployment metadata, run
diagram checks, check safe link/access visibility, and verify recovery claims
against an authorized runbook or test.

## Technical standards and invariants

**Use when:** several components must honor durable constraints such as
authorization ownership, data consistency, compatibility, or failure ordering.

**Suggested structure:** invariant; scope and owner; rationale; enforcement
points; prohibited state/transitions; tests/monitoring; exceptions and approval
owner; related decision.

**Example:** “A payment is settled only after provider confirmation; a browser
redirect alone never changes payment state.” Link the server-side confirmation
path and negative tests.

**Quality:** phrase the invariant in observable terms and name enforcement and
known gaps. **Avoid:** aspirational statements labeled as guarantees or vague
“best practice” language. **Validate:** find the enforcing code/constraint and
tests; mark unimplemented intent as such.
