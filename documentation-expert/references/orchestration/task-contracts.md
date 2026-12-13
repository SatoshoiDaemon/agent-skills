# Delegated task contracts

Never delegate a vague request such as “analyze the backend and document
everything.” Every task must include enough context to act independently and
return verifiable material.

## Required fields

Each contract specifies:

- **Objective:** one bounded question or deliverable.
- **Scope:** included domains and explicit exclusions.
- **Files/domains:** exact paths, packages, or components to inspect.
- **Authorized sources:** code, tests, contracts, Git refs, docs, or tools the
  task may consult.
- **Responsibilities:** investigation, draft, link check, review, or another
  named role.
- **Allowed operations:** read-only investigation, edits to owned files, local
  safe checks, or another explicit set.
- **Expected result and format:** use the structured return format in
  [evidence consolidation](evidence-consolidation.md).
- **Completion criteria:** what facts, paths, and checks must be returned.
- **Editing boundary:** files/sections the agent owns and protected files.
- **Evidence requirement:** claims must point to source paths, symbols/contracts,
  line ranges when useful, and repository revision.
- **Constraints:** no secrets, external mutation, unsafe execution, or unrelated
  cleanup; include any task-specific restrictions.

## Example contract

```text
Objective: Verify the current public event contract for account provisioning.
Scope: Event names, payload fields, delivery/retry guarantees, and linked docs.
Files/domains: packages/events/provisioning/, event schemas, producer and
  consumer tests, docs/events/provisioning.md.
Authorized sources: current worktree and Git HEAD; local tests may be read but
  not run unless the coordinator asks.
Responsibilities: Contract investigation, read-only.
Allowed operations: Read files, search references, inspect bounded Git history.
Expected result: Facts, evidence paths/symbols, conflicts, uncertainty, affected
  docs, recommendations, unresolved questions, and source revision.
Completion criteria: Each contract fact has a direct source or is marked unknown.
Editing boundary: Do not edit files.
Evidence: Cite exact file and relevant symbol or schema pointer; never return
  unsupported conclusions.
Constraints: Do not print secret values or contact external services.
```

For writing, name the exact owned file/section, whether to edit or return a
patch, the required audience and style, the evidence source for each new claim,
and any content that must remain unchanged.
