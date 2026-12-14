# testing-and-quality

An agent skill for Software Quality Engineering, Test Engineering, and Test Design Engineering. The skill is portable across languages and test stacks; its JavaScript, TypeScript, Node.js, API, web, PostgreSQL, Prisma, distributed-systems, monorepo, and CI examples are reference patterns, not mandatory technology choices.

## Contents

- SKILL.md: short operational entrypoint and reference router.
- references/: technical guidance, version notes, and focused workflows.
- scripts/: read-only report parsers and structural validators. They do not infer semantic test quality.
- assets/templates/: concise, evidence-oriented planning and reporting templates.
- evaluations/: 25 decision scenarios and an empirical A/B evaluation protocol.
- tests/: regression tests for the bundled scripts.

## Install

For Codex, copy or symlink this directory into ~/.codex/skills/testing-and-quality. For another Agent Skills-compatible host, install the whole directory in that host's configured skills directory. The workspace copy can also be used directly by an agent that supports loading skills from a path.

The skill follows the Agent Skills directory and frontmatter rules. It does not require installing Python packages; the bundled scripts use the Python standard library and require Python 3.10 or newer.

## Use

Invoke the skill for software testing and quality work. First inspect the target repository's own instructions, tool versions, scripts, test policy, and CI behavior. Load only the relevant reference from the router in SKILL.md. Reports passed to scripts must be local, trusted inputs; scripts do not execute tests or contact services.

Examples:

~~~sh
python3 scripts/analyze_coverage.py path/to/lcov.info
python3 scripts/analyze_mutations.py path/to/mutation-report.json
python3 scripts/analyze_test_results.py path/to/junit.xml
python3 scripts/compare_test_reports.py before.xml after.xml
python3 scripts/validate_traceability.py matrix.csv
python3 scripts/validate_skill.py .
python3 -m unittest discover -s tests -v
python3 evaluations/fixtures/verify_defects.py
~~~

See each script's --help output for supported schemas and options. Unsupported or ambiguous report formats produce an error instead of a guessed interpretation.

## Update policy

Recheck version-sensitive source pages and release notes before giving tool-specific guidance. Record consultation date, version or unversioned status, scope, limitations, and any changed recommendation in references/sources.md and CHANGELOG.md. See references/maintenance.md.

## License

No redistribution license was specified for this skill. Do not infer a license from the tools or sources it references.
