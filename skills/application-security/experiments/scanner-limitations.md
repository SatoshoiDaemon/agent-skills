# Experiment: scanner false positives and false negatives

## Procedure

1. Pin the scanner, rule pack/database, config and synthetic source fixtures.
2. Include one deliberately unsafe and one safe-near-miss example for each relevant rule family, plus unsupported abstraction, generated code and dynamic-flow examples.
3. Run locally without uploading source or enabling active credential verification.
4. Record detection, precision/recall counts only for this fixture set, runtime, exclusions, output redaction and rule versions.
5. Reproduce findings manually, then mutate/remove the vulnerable source and repeat.
6. Add a known blind spot as `INCOMPLETE` rather than inferring that a clean run means no flaw.

## Limits

Synthetic fixtures do not estimate real-world scanner accuracy. A scanner can be precise on a tiny corpus and still miss an entire language, framework, data flow or business logic class. Never present fixture results as assurance about a real application.
