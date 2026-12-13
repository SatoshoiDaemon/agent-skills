# Script support and limitations

All scripts use Python's standard library, read local report files, and perform no network calls or test execution. Python 3.10 or later is required. Input limits are 50 MiB for test/coverage/mutation reports and 10 MiB for traceability CSV. XML parsers reject DTD and entity declarations.

## analyze_coverage.py

Supported formats:

- **LCOV** records: SF, DA, FNDA, BRDA and end_of_record. Line, function and branch outcomes are reported when corresponding records exist. A BRDA taken count of dash is treated as uncovered.
- **Istanbul coverage-final JSON:** statement, function and branch count maps (s/f/b). Statements are called statements rather than lines. Labels use statementMap/branchMap locations when present.
- **Cobertura XML:** class filename and line number/hit counts. Branch aggregates are read only from condition-coverage values containing covered/total counts. Cobertura's aggregate does not identify which individual outcome is uncovered, so the script does not invent branch identities.

Auto-detection uses .xml for Cobertura, .json for Istanbul, and other suffixes as LCOV; override with --format when needed. This supports only these documented report shapes. It does not understand every variation produced by coverage tools.

## analyze_mutations.py

Supports the Stryker Mutation Testing Elements report structure with schemaVersion major 1 or 2, thresholds, files, language, source, and per-file mutants. Statuses are summarized as reported, including Killed, Survived, NoCoverage, Timeout, CompileError, RuntimeError, Ignored and Pending.

The all-valid score uses (Killed + Timeout) / (Killed + Timeout + Survived + NoCoverage). The covered-only score uses (Killed + Timeout) / (Killed + Timeout + Survived). Error, ignored and pending statuses are listed separately and excluded. These formulas follow the linked Stryker documentation; verify formula changes if the producer schema evolves. The script cannot decide behavioral relevance or equivalent-mutant status.

## analyze_test_results.py and compare_test_reports.py

Supported inputs:

- JUnit XML with testsuite or testsuites root and testcase elements.
- Jest-compatible JSON with a testResults array and per-suite assertionResults array containing stable names and statuses.

Vitest or another runner is supported only if its emitted JSON has this same tested Jest-compatible shape. The scripts do not guess other JSON schemas. Comparison requires both inputs to use the same format and matches by suite/class plus test name; duplicate names are numbered in encounter order. Renames and reordering of duplicate names may appear as additions/removals.

## validate_traceability.py

Reads UTF-8 CSV with the column names from assets/templates/requirements-traceability.md (punctuation and case are ignored). It checks required columns, non-empty requirement/test/oracle fields, duplicate requirement/test pairs and missing evidence/risk warnings. It does not read Markdown tables or validate semantic truth.

## validate_skill.py

Checks SKILL.md presence, a conservative scalar-only YAML frontmatter subset for required name and description, folder/name agreement, description length, unfinished scaffold markers and relative Markdown link targets. It does not implement a complete YAML or Markdown parser, validate anchors, validate host-specific UI metadata, or judge skill behavior.

## Output and privacy

Use --json for machine-readable summaries. Reports may contain paths, names, test descriptions, source or mutation data; review output before sharing. Scripts never upload or redact source reports automatically.
