# Fuzz testing and adversarial inputs

Fuzzing explores unexpected input combinations and structure. Use it for parsers, decoders, serializers, protocols, validation, file formats, schema processing and state machines where ordinary examples are unlikely to cover the input space.

## Methods

- Random fuzzing mutates or generates values without needing a precise format model.
- Grammar-based fuzzing creates syntactically meaningful structures from a grammar.
- Structure-aware fuzzing preserves enough format structure to reach deeper logic.
- Coverage-guided fuzzing uses execution feedback to favor inputs that reach new paths.
- Differential testing compares independent implementations or versions against the same input.
- Corpus minimization removes irrelevant bytes or operations while retaining the failure.

For each crash, timeout or mismatch, save the exact input, seed, tool/runtime version, command, and environment; minimize it and add a regression fixture if the behavior matters.

## Adversarial dimensions

Probe malformed encodings, truncated input, duplicate keys, invalid nesting, deep recursion, huge lengths, integer overflow, Unicode normalization, surrogate pairs, bidirectional text, invalid MIME data, decompression ratios, parser differentials, and resource exhaustion. Define execution time and memory bounds.

Use synthetic data and isolated, disposable services. Fuzz only systems for which the user has authorized testing; do not send generated traffic to public or production services. Do not assume a parser failure is harmless: inspect partial writes, file creation, event publication and cleanup.

Fuzz coverage is an exploration technique, not exhaustive proof. A corpus can miss important structure, and a coverage-guided target may not model semantic validity. Combine with structured properties, specification-based cases and manual threat modeling.
