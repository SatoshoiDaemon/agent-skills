# `readme` module: GitHub-ready README

Create or improve the project-root README for a person discovering the project
on GitHub. Derive every claim from the real repository and keep the README a
gateway into deeper documentation.

## Useful content, in project-appropriate order

- Project name and one-sentence purpose; maturity/status if verified.
- Concise capabilities and limitations.
- Prerequisites and supported runtime/tool versions.
- Installation and configuration with safe placeholder values.
- Minimal quickstart and copyable usage examples.
- Architecture overview and links to detailed docs.
- Development, test, format, lint, and typecheck commands that exist.
- Deployment/operations only when this repository owns those procedures.
- Security/secrets guidance, documentation index, and contribution path.
- License and acknowledgments only when verified.

## Quality and validation

Make the first screen understandable without reading the repository. Use a
logical heading hierarchy, stable relative links, descriptive labels, and
commands with working-directory and prerequisite context. Badges must point to
real maintained workflows. Never include credentials, private URLs, unsupported
capabilities, imagined CI, or unverified test/deployment claims. Distinguish
local development from production operations. Link to canonical details rather
than duplicating every `docs/` page.

Validate links and anchors from the README's own directory, check all claims
against source, and render with the target platform when platform extensions
matter. For a public project, verify any claimed license or badge target from
its actual metadata.
