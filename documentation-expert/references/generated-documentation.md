# Generated documentation

Use generated documentation where structured sources already own stable facts
and reproducible output improves accuracy or discovery. Generated reference is
not a substitute for tutorials, workflows, rationale, failure guidance, or
contract enforcement.

## Source and artifact boundary

Maintain an explicit chain:

```text
authoritative input → generator and configuration → generated artifact → published view
```

Typical sources include OpenAPI, AsyncAPI, JSON Schema, TypeDoc/JSDoc input,
Rust public API comments, Python docstrings, CLI help, configuration schemas,
and package metadata. Select exact versions and dialects for the project; this
list does not imply the bundled analyzer supports all of them.

For every generated artifact, record its editable input, command, tool version,
output path, and CI/publishing owner. Mark generated output so contributors do
not edit it accidentally. Human-authored explanation belongs alongside the
artifact or in a supported extension source.

## Quality criteria

- Source identifiers and output are linked clearly.
- Generation is reproducible from a clean project state.
- Output diff is reviewable and includes compatibility changes.
- Hidden/private/internal APIs are filtered according to project intent.
- Generated examples are compiled/validated when supported.
- Search, links, anchors, version selectors, and navigation work after publish.
- The source itself is contract-checked against implementation and tests where
  feasible.

## Failure modes and validation

Do not hand-edit files overwritten by generation. Do not assume generated from
code means canonical: the code may not be the public contract, and the generator
may omit constraints, auth, operational behavior, or version history. Avoid
committing large generated output if the product's workflow publishes it from a
build artifact instead.

Validate the declared command and tool version, regenerate in a disposable or
clean worktree when needed, compare output, check source and downstream links,
and confirm publishing uses the expected artifact. If the generator is absent,
mark the output stale/unknown and identify the source owner; do not patch the
generated result as a lasting fix.
