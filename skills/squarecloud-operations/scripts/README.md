# Script usage

All scripts use Python 3.10 or newer and standard-library modules only. Run the examples from the skill root directory:

## Refresh official sources

Fetch the current llms.txt index, OpenAPI contract, volatile runtime/plan/MCP/CLI/error docs, and latest official GitHub releases for the CLI, SDKs, action, and VS Code extension. The manifest records retrieval times, versions, ETags, and digests:

    python3 scripts/refresh_sources.py --output /tmp/squarecloud-refresh

To fetch all indexed English Markdown docs, with HTML fallback when a Markdown URL is unavailable:

    python3 scripts/refresh_sources.py --output /tmp/squarecloud-refresh --download-pages

The script writes evidence files only to the requested output directory. Review the manifest and diff it against SOURCES.md and references before updating the skill. It does not rewrite knowledge files automatically.

## Validate the skill

    python3 scripts/validate_links.py

Checks name/description frontmatter, the 500-line main-file limit, relative file paths, and local heading fragments. External links are not fetched.

## Validate a deployment package

    python3 scripts/validate_package.py /path/to/app.zip

Checks for a root Square Cloud config, required fields, MAIN path, unsafe ZIP paths, common secret filenames, and known CLI exclusions. Warnings need operator review; the script does not upload, change infrastructure, scan secret contents, or reproduce all ignore-pattern behavior.
