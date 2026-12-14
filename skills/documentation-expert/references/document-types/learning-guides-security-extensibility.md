# Learning, reference, security, and extension documentation

## Onboarding

**Use when:** a new contributor or user must reach a first meaningful success
and understand the project's basic shape.

**Suggested structure:** audience and prerequisites; supported environment;
setup; first successful task; expected outcome; concepts needed for next steps;
where to go next and how to get help.

**Example:** a new maintainer follows a local-only quickstart, runs one unit
test, sees the expected output, and then lands at the domain map and contribution
guide.

**Quality:** copyable steps work on a clean supported environment; explain
expected output and likely setup failures; keep architecture detail selective.
**Avoid:** requiring production credentials, assuming undocumented local state,
or combining a tutorial with a full reference dump. **Validate:** follow from a
fresh environment, check each command/version and links, and ask a representative
newcomer to identify unclear assumptions.

## Tutorials

**Use when:** the reader wants a guided learning experience that builds skill
through a safe example.

**Suggested structure:** learning goal; starting state and prerequisites;
numbered stages; explanation of concepts as introduced; expected checkpoints;
finished result; next learning step.

**Example:** a tutorial creates a disposable local project, adds one read-only
API call, displays a fixture response, then explains the request and response
types after the learner has observed them.

**Quality:** learner succeeds in a controlled environment and understands the
outcome; steps do not require unexplained decisions. **Avoid:** production setup,
an unconstrained reference, or task instructions that assume expertise. **Validate:**
run end to end from the stated starting point, use a clean fixture, and verify
the final behavior and rendered code.

## How-to guides

**Use when:** an informed reader has a concrete goal and needs a direct
procedure.

**Suggested structure:** task/outcome; prerequisites; ordered steps; expected
results; alternatives/failure recovery; related reference.

**Example:** “Rotate a staging webhook secret”: confirm the endpoint owner, add
the new secret, verify signatures in staging, then remove the old secret after
the overlap window. Use exact system steps only after validating them.

**Quality:** solve one concrete problem efficiently; explain branches only when
they change the outcome. **Avoid:** teaching all background concepts in the
procedure or presenting a goal-free sequence. **Validate:** execute the
procedure in a safe target; confirm options, permissions, and outcome.

## Technical reference

**Use when:** readers need to look up stable facts quickly.

**Suggested structure:** scope/version; lookup index; entries grouped by
contract, command, symbol, field, error, or config; defaults/constraints;
cross-links and source authority.

**Example entry:** `--output-format`: `text` or `json`; default `text`; writes
only to stdout; available since CLI `2.3`. Each value needs source verification.

**Quality:** exhaustive within its declared scope, precise and skimmable, with
meaningful stable identifiers. **Avoid:** combining reference with an onboarding
story or restating types without useful semantics. **Validate:** compare entries
to authoritative schema/help/exports, check version support, links, and generated
output.

## Security documentation

**Use when:** a boundary, operator instruction, integration, vulnerability
reporting path, or security guarantee is relevant to users or maintainers.

**Suggested structure:** scope and threat boundary; identities and permissions;
data handled; security-relevant guarantees and limitations; secret handling;
safe configuration; incident/reporting contact; version applicability and
source.

**Example:** “The browser may request an export, but the server checks the
authenticated user's tenant membership before reading export data.” Link to the
authorization implementation and tests; do not expose a bypass recipe.

**Quality:** claims match enforced controls and state residual limitations;
avoid disclosing exploitation details that create risk; make safe practices
actionable. **Avoid:** absolute claims such as “secure” with no threat model,
publishing credentials, or claiming a control based only on frontend behavior.
**Validate:** security review against auth/policy code, threat model, tests, and
deployment settings; review audience and disclosure risk.

## Extensibility, plugins, and configurable systems

**Use when:** downstream users customize behavior or register supported
components.

**Suggested structure:** supported extension point; stable/experimental status;
registration/lifecycle; inputs and outputs; compatibility; permissions/trust;
limits and failure isolation; configuration; minimal working example; tests and
diagnostics; upgrade/removal policy.

**Example:** a minimal `plugin.json` names `apiVersion: 2` and a supported
capability; the guide shows a local test fixture and the host's rejection of an
unsupported API version.

**Quality:** state exactly what is public and supported; specify error and
version semantics; explain how to verify an extension. **Avoid:** exposing
private implementation hooks as stable API or implying isolation that is not
enforced. **Validate:** run a sample extension in the supported host, test
invalid inputs and failures, verify version constraints and permission checks.
