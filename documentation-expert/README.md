# Documentation expert

An explicitly activated skill for investigating, creating, maintaining,
structuring, validating, and reviewing technical documentation. It supports
single-agent use and optional, bounded delegation when a compatible agent
runtime is available.

## Activation

Invoke the skill explicitly or give a clear documentation objective. Editing
code by itself does not activate it. `decisions` is the only passive module,
and only while the skill is explicitly active. The policy in
[`agents/openai.yaml`](agents/openai.yaml) keeps implicit invocation disabled.

## Modules

The original modules remain available: `audit`, `update`, `create`, `organize`,
`readme`, and `decisions`. The manual modules `coverage`, `impact`, `verify`,
`generate`, and `review` extend the workflow. Read the concise router in
[`SKILL.md`](SKILL.md), then load only the relevant module references.

## Resources

- `references/` contains evidence methods, information architecture, writing,
  agent-oriented documentation, lifecycle guidance, orchestration, modules,
  and document-type guidance.
- `scripts/doc_tool.py` provides local inventory, link, coverage, drift, impact,
  example, terminology, graph, evidence-map, and report commands. See
  [`scripts/README.md`](scripts/README.md) for formats and limits.
- `assets/` contains searchable patterns and antipatterns, reusable templates,
  delegation task contracts, and JSON schemas.
- `examples/` contains small, reproducible input fixtures.
- `tests/` tests supported tool behavior using Python's standard library.
- `evaluations/` contains adversarial skill scenarios and evaluation criteria.
- [`SOURCES.md`](SOURCES.md) tracks research provenance, versions, and reuse
  notes. Summaries here are original; upstream texts and templates are linked,
  not copied.

Run the local suite from this directory with:

```sh
python -m unittest discover -s tests -v
```

The tools require Python 3.10 or newer and have no mandatory third-party
dependencies. They are deterministic local aids, not semantic proof or a
replacement for inspecting the implementation and contracts.
