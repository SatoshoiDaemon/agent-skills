# Evidence consolidation and return format

Investigator agents return structured evidence, not just a narrative conclusion.
Use this shape in Markdown or JSON; omit unavailable values explicitly rather
than guessing.

```text
Objective and scope:
Repository revision / source snapshot:
Verified facts:
  - Claim:
    Evidence: path, symbol/contract/test, useful line range
    Evidence class: implemented | tested | documented | intent | observed | historical
    What this proves / does not prove:
Conflicts and divergences:
Uncertainties and assumptions:
Affected documents:
Recommendations:
Checks actually performed (command, version, result):
Skipped or unavailable checks:
Unresolved questions / likely owner:
```

Every material claim needs a verifiable path, symbol, schema pointer, test,
configuration key, decision, execution result, or revision. Line ranges are
optional and should be rechecked before publication. Distinguish direct source
inspection from inference and reported execution. Attach sanitized output only
when it helps reproduce the result.

The coordinator checks that the cited source exists in the stated revision,
that it supports the exact claim, and that no higher-authority source conflicts.
Combine compatible facts without erasing which domain they describe. Preserve
contradictions and unknowns for explicit resolution. Do not convert a
subagent's lack of findings into proof of completeness.
