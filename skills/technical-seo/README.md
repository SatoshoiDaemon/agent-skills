# technical-seo

An agent-agnostic Agent Skill for technical SEO investigation and engineering. It consolidates workflows for audits, implementation, remediation, regression review, and planning with task-specific technical references and offline validation helpers.

## Contents

- `SKILL.md`: concise entrypoint, routing, limits, and helper commands.
- `references/`: on-demand technical guidance, workflows, and source catalog.
- `scripts/`: standard-library Python tools that inspect local artifacts only.
- `tests/`: offline tests for scripts and evaluation coverage.
- `evaluations/`: behavior scenarios and a rubric for testing skill use in different agents.
- `NOTICE.md` and `LICENSE`: upstream attribution and license terms.

## Install

Copy the entire `technical-seo` directory into a skill discovery directory supported by the target agent. Keep `SKILL.md`, `references/`, and `scripts/` together. For example, current documented user/project skill locations include:

| Agent | User scope | Project scope |
| --- | --- | --- |
| Codex | `~/.agents/skills/` | `.agents/skills/` |
| Claude Code | `~/.claude/skills/` | `.claude/skills/` |
| Gemini CLI | `~/.gemini/skills/` or `~/.agents/skills/` | `.gemini/skills/` or `.agents/skills/` |

Discovery and invocation behavior can change by agent version. Follow the target agent's current documentation if it differs. For an explicit request, ask the agent to use `technical-seo`; automatic activation depends on that agent's discovery implementation.

To use the bundled helpers, install Python 3.11 or newer. They need no third-party packages and make no network requests:

```sh
python3 technical-seo/scripts/validate_skill.py
python3 technical-seo/scripts/audit_static_site.py ./path/to/build --base-url https://www.example.com
python3 technical-seo/scripts/audit_static_site.py ./path/to/build --base-url https://www.example.com --check-local-links
python3 technical-seo/scripts/compare_reports.py before.json after.json
```

Run the offline test suite from this directory:

```sh
python3 -m unittest discover -s tests -v
```

## Portability status

The package follows the open Agent Skills file shape and uses Markdown references, relative paths, and optional standard-library scripts. The package has been validated locally with its own validator and tests. Codex, Claude Code, Gemini CLI, and other compatible agents were not separately run against it; agent compatibility is therefore **by specification and package structure**, not an empirical interoperability claim.

## Scope and limits

The static auditor can prove facts visible in the supplied build artifacts. It does not issue HTTP requests, follow redirects, crawl a live host, render client-side code, inspect a search-engine index, or measure field performance. A report from it is one evidence source, not a complete live-site audit. See the selected workflow and relevant technical references before drawing conclusions.

## Reference lineage

The original project, commit, license, component mapping, and decisions about platform-specific features are recorded in [NOTICE.md](NOTICE.md). Official and standards-based references, checked on 2026-12-13, are listed in [references/sources.md](references/sources.md).
