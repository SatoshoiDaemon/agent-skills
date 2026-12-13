# Documentation coverage

Coverage asks whether the documentation enables the tasks and decisions that
matter to its audiences. It is not a count of pages, words, symbols, links, or
lines. A short canonical API contract can be stronger coverage than a long
duplicate guide.

## Documentable surfaces

Select only applicable surfaces:

- public APIs, events, protocols, compatibility and error contracts;
- domains, owners, component boundaries, critical workflows and invariants;
- configuration, environment variables, defaults, permissions and secrets
  handling;
- data models, migrations, retention, data ownership and recovery;
- integrations, dependencies, plugins, SDKs and extension points;
- operational tasks, deployment, observability, incident response, backup and
  restore;
- accepted architectural decisions and significant alternatives;
- onboarding, development/release commands, security boundaries and user tasks.

Include internal surfaces when their absence creates material maintenance or
operational risk; do not demand individual documentation for each function,
class, or low-level implementation detail.

## Coverage matrix

For each surface, record audience/task, importance, canonical source, current
document, factual status, discoverability, and gap type:

- **Absent:** no explanation exists where one is needed.
- **Partial:** useful content exists but omits a decision-critical path, error,
  prerequisite, or audience.
- **Stale/conflicting:** a claim is outdated or disagrees with evidence.
- **Undiscoverable:** content exists but the reader has no practical route to it.
- **Unverifiable:** claim or example cannot be tied to a source or safe check.
- **Adequate:** sufficient for the declared reader task and current scope.

Prioritize gaps by practical impact: severity if misunderstood; likelihood of
the task occurring; breadth of affected users/components; exposure to data loss,
security, compatibility, or cost; uncertainty; and maintenance cost. Use
qualitative classes such as critical/high/medium/low and explain the reason.
Do not calculate a composite score that implies precision unsupported by
evidence.

## Procedure

1. Define products, domains, audience tasks, release scope, and risk context.
2. Discover candidate surfaces from actual routes/specs/config/tests/models,
   commands, operations, public exports, and accepted decisions.
3. Map each important surface to one canonical reference and the task it
   supports. Check links and search terms, not only physical proximity.
4. Verify representative claims from the sources of truth. For high-risk
   surfaces, inspect both happy and failure paths, security/ownership limits,
   and recovery.
5. Classify gaps; identify no-change items and heuristic uncertainty.
6. Recommend the smallest useful remedy and a validating follow-up.

## Automation boundary

`doc_tool.py coverage` supports an explicit JSON manifest and JSON OpenAPI
documents as described in [the tool guide](../scripts/README.md). Exact IDs and
explicit document mappings are useful traceability; keyword matches are only a
heuristic. The analyzer cannot assess whether prose is sufficient, whether a
contract is materially important, or whether code enforces it. Report those
judgments with evidence.
