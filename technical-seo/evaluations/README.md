# Behavioral evaluation suite

`scenarios.json` contains 15 realistic prompts and expected workflow, references, required behaviors, and failure modes. It covers SSR, client-rendered SPA, static generation, localization, e-commerce, public/private routes, invalid sitemap, wrong canonical, accidental noindex, invalid JSON-LD, performance regression, missing browser, missing internet, migration planning, and hostile page content. Together they exercise all five workflows.

This is a scenario specification, not an automated model evaluation. `tests/test_evaluation_scenarios.py` checks that the inventory is complete and structurally usable; it does **not** prove a model will select the skill, follow the workflow, resist every prompt injection, or produce a correct diagnosis. Run the prompts with the target agent version and retain outputs before making empirical compatibility claims. Use `rubric.md` to review results.
