# Technical writing and editing

Use the project's style guide first. Where it is silent, use a consistent
technical-writing reference appropriate to the audience and locale. Google and
Microsoft guides offer useful defaults, not universal product requirements.
Prefer clarity and domain consistency over mechanical compliance.

## Page purpose and reader task

Begin with the reader's goal, prerequisites, and expected outcome. Put scope and
important constraints near the procedure or contract they affect. Use concrete
verbs, active voice when actor responsibility matters, and one main idea per
paragraph. Explain why a non-obvious step exists when that reason affects
security, consistency, rollback, cost, or success.

Label statements as required behavior, guarantee, recommendation, example,
warning, hypothesis, or historical note when a reader could mistake one for
another. Define domain terms and acronyms at first use. Use stable canonical
terms afterward; record meaningful aliases and deprecated names in a glossary.

Do not say “simply,” “just,” “obviously,” or “always” to hide prerequisites or
exceptions. Avoid speculative claims, marketing language, vague time words,
unexplained status names, and prose that merely narrates the implementation
process.

## Procedure and reference writing

Use numbered steps for actions whose order matters, and bullets for unordered
facts. One step should normally have one action and one observable result. State
the working directory, permissions, version, environment, and expected output
when those affect reproducibility. For recovery procedures, include stop
conditions, checkpoints, failure branches, safety implications, and a verified
recovery path.

Organize reference content around stable lookup keys: symbol, endpoint, event,
configuration name, command, schema field, status, error, compatibility, or
version. Put defaults and allowed values next to the setting. Explain behavior
that types or schemas do not encode, such as ordering, idempotency, ownership,
limits, or failure semantics.

## Markdown and accessibility

- Use one document title, a logical heading hierarchy, descriptive link labels,
  and short scannable sections.
- Use fenced code blocks with a language tag. Keep outputs clearly separate from
  commands, and avoid unstable or unverifiable output transcripts.
- Keep blank lines around lists, tables, block quotes, and code fences where the
  target syntax requires them. Avoid raw HTML unless the documented renderer
  requires it and the result has been checked there.
- Use tables for compact comparisons, not long paragraphs, procedures, or data
  that must reflow well on a narrow screen.
- Give meaningful images concise alternative text; mark decorative images
  appropriately in the publishing system. Explain what a screenshot proves and
  the product version if relevant.
- Avoid color-only distinctions, overly long link text, ambiguous “here” links,
  and non-semantic visual structure.
- Use CommonMark for portable content. Add GFM or renderer-specific features
  only when the target renderer is known; validate in that renderer for features
  that change meaning or navigation.

## Examples

Examples should be small enough to understand, complete enough to reproduce, and
representative of supported behavior. Show safe placeholder credentials such as
`YOUR_API_TOKEN`; never real secrets, private URLs, or production records.
Include prerequisites, imports, expected result, and cleanup when applicable.
Prefer a tested fixture or generated example when the interface changes often.
Classify side effects before execution. Read-only examples may still expose
sensitive data, make external calls, or incur cost, so do not infer safety from
the verb “read.”

**Weak:** “Run the migration.”

**Better:** “From the repository root, run `npm run db:migrate` against a local
disposable database. The command applies pending migrations and changes the
schema. Check the final migration status with `npm run db:status`.”

The second example is only acceptable if the actual scripts and effects have
been verified in that repository.

## Terminology and localization

Keep a project glossary for concepts with competing names, status labels,
acronyms, translations, capitalization, or deprecated terms. Distinguish an
alias that helps search from a synonym safe to use in the contract. Avoid
translating API identifiers or CLI syntax. Localize reader-facing prose only
with ownership and version policy for each locale; never allow a translated
page to become an accidental competing contract.

## Editorial review

Review technical facts before grammar polish. Check task completion, missing
prerequisites, sequence, error paths, safety, version scope, and evidence. Then
edit for clarity, consistency, useful headings, link text, and rendered layout.
Record blockers and optional preferences separately. A style preference is not
a correctness defect unless the project has made it a requirement.

See [the source catalog](../SOURCES.md) for the researched style references and
their scope.
