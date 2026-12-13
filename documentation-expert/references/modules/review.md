# `review` module

Review technical and editorial quality independently when requested or when a
high-impact, extensive, security-sensitive, payment, migration, or complex
investigation merits a second pass. When delegated, the reviewer must inspect
the sources of truth rather than only the author's summary.

Check factual assertions, contracts, commands/examples, security, invariants,
terminology, material omissions, contradictions, navigation, audience fit,
version scope, and maintainability. Categorize findings as:

- **Required correction:** demonstrable correctness, safety, contract, or task
  completion issue.
- **Unresolved:** source authority or evidence is insufficient.
- **Optional improvement:** helpful but not required for correctness.
- **Style preference:** preference without an applicable project requirement.

For each required finding, provide location, evidence, consequence, and a
concrete correction. Report source revision and checks performed. Avoid
self-confirming review and indefinite review cycles; one author pass and one
independent pass are usually enough unless new evidence changes the result.
