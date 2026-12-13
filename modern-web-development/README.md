# modern-web-development

An independent Agent Skill for engineering modern browser applications. It combines concise task routing with focused, load-on-demand references, operational workflows, scenario-based behavioral evaluations, a local inventory builder, and a structural validator.

## Install

Copy the whole modern-web-development directory into the skills directory recognized by the target coding agent. The Agent Skills format requires the folder name and frontmatter name to match. Keep references/ and scripts/ beside SKILL.md; the entrypoint links to them with relative paths.

The skill itself has no runtime package dependencies and does not require network, an MCP server, Chrome DevTools, or a specific agent. Python 3.9+ standard library is needed only for the optional maintenance and validation scripts.

## Use

Invoke modern-web-development explicitly or let the agent's normal skill discovery select it for browser-side implementation, modernization, compatibility, accessibility, performance, or architecture work. Follow the workflow table in SKILL.md and load only the relevant references.

For offline discovery, use rg over references/ and the preserved guide corpus. Upstream source files remain individually addressable under references/upstream/. The upstream search/retrieve CLI is optional and is described in references/modernization.md; its separate source-repository developer command for Baseline status requires the upstream checkout and dependencies. Neither is part of this skill's dependency chain.

## Validate and refresh the inventory

From this directory:

    python3 scripts/validate_skill.py .
    python3 scripts/build_manifest.py
    python3 scripts/build_guide_inventory.py

The validator checks the Agent Skills frontmatter constraints, required files, internal links in authored documentation, and unfinished placeholders. The manifest builder reports upstream snapshot metadata, corpus counts, evaluation fixture counts, and categories. The inventory builder creates a CSV of every raw source guide, its published/draft state, feature IDs, file list, and content hash. All scripts use only the Python standard library.

For source updates, follow the dedicated update procedure in references/modernization.md and the maintenance record in CHANGELOG.md. Compare new upstream commits and generated inventories before replacing archived material.

## Contents

- references/ — platform, architecture, compatibility, safety, and workflow guidance.
- references/upstream/ — preserved upstream skill guides, source use cases, source README catalog, and architecture/evaluation documentation.
- evaluations/ — 18 behavior-oriented tasks, score guidance, and an A/B protocol. These are proposed evaluations for this skill, not upstream results.
- scripts/ — dependency-free inventory and structure helpers.
- tests/ — unit tests for the helpers.
- LICENSE and NOTICE.md — Apache 2.0 terms and upstream attribution.

