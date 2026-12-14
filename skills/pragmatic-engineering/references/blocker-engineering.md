# Blocker engineering

Use this reference before declaring a task impossible, abandoning an approach, or requesting user intervention.

## Classify the issue

- **Confirmed blocker:** direct evidence shows a necessary operation cannot proceed within current authorization and capabilities.
- **Suspected blocker:** a plausible obstacle exists but its applicability or effect is unverified.
- **Missing information/configuration/capability:** state exactly what is absent; determine whether it is essential or conventionally named.
- **Permission or policy restriction:** an explicit authorization boundary or applicable rule excludes the operation. Preserve it.
- **Temporary failure:** a transient error or outage; distinguish it from a permanent limit and avoid identical retries without a reason.
- **Tool limitation:** one interface is unavailable; check for another authorized interface such as an official CLI or API.
- **Unverified assumption / non-blocking concern:** unresolved but not yet shown to prevent the objective.

## Investigation

Identify the precise operation and its success condition. Find the actual requirement for that operation. Inspect available and authorized configuration, behavior, role/capabilities, contracts, documentation, and relevant errors. Test the cheapest safe check that can decide whether the requirement is met. Distinguish capability from naming without treating capability as permission: a working credential may still be prohibited by an explicit policy or intended privilege separation. Consider alternate routes, partial progress, and whether only one subtask is blocked. Do not expose secrets while checking configuration.

Use this compact sequence when useful:

1. What exact operation is blocked, and what prerequisite does it need?
2. What direct evidence shows the prerequisite is absent or the operation failed?
3. Is the restriction explicit and applicable, or inferred from a name, default, missing tool, or generic advice?
4. What authorized read-only or reversible check could settle the question?
5. What existing capability or alternative interface can satisfy the same requirement?
6. What progress remains possible without crossing a boundary?

## Decision and communication

Continue if the requirement is met and applicable policy permits use. If a temporary or tool failure is likely, use a bounded, non-identical retry or an alternate supported interface when its expected value justifies the cost. If authorization or a material prerequisite is truly absent, stop only the affected operation; do not work around the boundary. Ask for user intervention only when the missing decision or access cannot be obtained through authorized available means.

When reporting a confirmed blocker, give: affected operation; required prerequisite; evidence and what was actually attempted; applicable constraint; alternatives checked; impact and remaining work; and the minimum intervention needed. Label untested hypotheses as such. Never present a speculative concern as a confirmed blocker.

For the six reference cases, see [case studies](case-studies.md); for an optional record format, see `../assets/blocker-assessment-template.md`.
