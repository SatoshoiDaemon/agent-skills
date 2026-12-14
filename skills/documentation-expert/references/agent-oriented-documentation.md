# Documentation consumed by coding agents

Use this reference when agents must find project facts, understand contracts,
or complete a bounded maintenance task. Agent consumers benefit from precise,
retrievable documentation, but most project documentation should remain useful
to its human audience too.

## Separate project facts from operating instructions

Project documentation explains the system: architecture, domain vocabulary,
contracts, invariants, decisions, workflows, and evidence. Agent instruction
files (such as repository-specific `AGENTS.md` or an explicitly activated
skill) explain how an agent should operate in a context: where to look, which
commands to use, what boundaries to preserve, and how to report. These files
can link to project documentation; they should not become copies of every
design note or API reference.

Use an instruction file for stable operational guidance that applies to agent
work in that repository. Use ordinary docs for product contracts and shared
engineering knowledge. Do not convert every README, ADR, or runbook into an
instruction file, and do not duplicate facts merely because an agent might
read them.

## Context efficiency and progressive loading

- Keep a small entry index that names domains, canonical sources, owners, and
  task-specific references.
- Split detail by domain and task, with links from the entry point. Load only
  references needed for the request; avoid concatenating the whole docs tree
  into every prompt.
- Put the most actionable facts first: scope, contract, invariant, command,
  source path, failure mode, and verification.
- Use stable headings, exact identifiers, aliases that aid retrieval, and
  explicit relationships. This improves both browsing and search.
- Prefer a concise canonical statement with links to code/specs over copied
  implementation blocks that will drift.
- State negative scope deliberately: what a component does not own, what a
  workflow must not change, and known unsupported behavior.

An index can be semantic without being verbose. Useful entries say what a
document answers and when to load it, rather than repeating its contents.

## Contracts and boundaries

Document externally meaningful contracts explicitly: inputs, outputs, defaults,
errors, compatibility, ordering, authority, data ownership, security boundaries,
retry/idempotency rules, and observable outcomes. Record invariants where
several files participate in enforcing them. State non-goals and unsupported
behavior explicitly when they prevent an agent from expanding scope. Distinguish a normative guarantee
from explanatory rationale, a proposed design, and a historical state.

Use explicit terms for domain boundaries and owners. Link the concept to
implementation and tests when identifiers are stable and the link materially
helps verification. Prefer a symbol name or source path to duplicating a large
code excerpt. A code link verifies location, not semantic correctness.

## Commands and structured examples

For commands, include exact working directory, required version, required
environment names (not secret values), effects, safe target, and a check for
success. Put a copyable command beside its preconditions. Separate local,
staging, and production operations.

For executable examples, declare language, prerequisites, inputs, expected
result, effects, and a validation route. Keep example records parseable where
automation benefits, but preserve a readable Markdown form for humans. Do not
present guessed output as observed output.

## Conflicting sources and recovery

When instructions, docs, code, tests, or contracts disagree, identify the claim
and authority boundary. Do not let whichever file an agent read last silently
win. Give a procedure to locate the canonical source and identify an owner when
authority is unclear. If evidence cannot settle it, report the uncertainty
before making a consequential change.

Support selective retrieval with indexes, domain maps, glossary aliases,
document tags, path links, and stable contract IDs where those structures are
maintained. Avoid needless ontology work, excessive file fragmentation, and
context flooding. Reuse a reference from multiple entry points rather than
duplicating the full guidance in each agent prompt.
