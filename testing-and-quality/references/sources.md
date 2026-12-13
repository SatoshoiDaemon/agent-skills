# Research sources and version record

Consulted on 2026-12-13. A live documentation URL is mutable; use the exact installed version's docs and release notes before applying version-specific API guidance. “Unversioned” means the page did not identify a version during consultation. Scope describes how this skill uses a source; it is not an endorsement of every recommendation on that site.

## Standards and engineering foundations

| Source | Version/status observed | Scope used | Limitations and version notes |
|---|---|---|---|
| [Agent Skills specification](https://agentskills.io/specification) | Live spec, no release identifier displayed | Directory structure, required SKILL.md, frontmatter constraints, optional resources | Body format is intentionally unrestricted. The host's discovery and UI metadata may add separate conventions. |
| [ISTQB CTFL syllabus](https://www.istqb.org/wp-content/uploads/2024/11/ISTQB_CTFL_Syllabus_v4.0.1.pdf) | v4.0.1, dated 2024-09-15 | Terminology and examples for equivalence partitioning, boundary values, decision tables, state transitions, statement and branch coverage, exploratory testing | Certification syllabus, not a complete modern test-engineering manual. Use techniques with risk and project context. |
| [Software Engineering at Google, ch. 11](https://abseil.io/resources/swe-book/html/ch11.html), [ch. 12](https://abseil.io/resources/swe-book/html/ch12.html), [ch. 13](https://abseil.io/resources/swe-book/html/ch13.html), and [ch. 14](https://abseil.io/resources/swe-book/html/ch14.html) | Online edition, no page version observed | Test scope/size, maintainability, doubles, larger tests, determinism | Google practices are experience from one organization, not universal ratios or policy. The chapters explicitly describe local definitions. |
| [Google Testing Blog: Test Behavior, Not Implementation](https://testing.googleblog.com/2013/08/testing-on-toilet-test-behavior-not.html) and [Test Behaviors, Not Methods](https://testing.googleblog.com/2014/04/testing-on-toilet-test-behaviors-not.html) | Individual posts dated 2013-08 and 2014-04 | Public behavior, maintainable assertions, test intent | Practitioner guidance, not a universal ban on interaction or implementation assertions; some internal performance/caching guarantees may require them. |
| [Fowler Testing guide](https://martinfowler.com/testing/) and [Practical Test Pyramid](https://martinfowler.com/articles/practical-test-pyramid.html) | Guide live; pyramid article dated 2018-02-26 | Test portfolio shapes, test terminology, exploratory practice, AAA/Given-When-Then | Fowler describes heuristics, not standards. The article warns against treating names or pyramid shape as universal. |
| [Google SRE book: Testing for Reliability](https://sre.google/sre-book/testing-reliability/) | Online first-edition book, no page version observed | Reliability testing, test environments, risk and failure behavior | SRE context and examples reflect a large-scale operational organization. Derive local SLOs and authorization. |

## Runtimes and test frameworks

| Source | Version/status observed | Scope used | Limitations and version notes |
|---|---|---|---|
| [Node.js test runner](https://nodejs.org/api/test.html) | Node.js v26.15.0 documentation | Native runner, async tests, mocking, timers, coverage and reporters | Current docs do not imply support in an older project's Node runtime. Match APIs to deployed Node. |
| [Vitest guide](https://vitest.dev/guide/), [Vitest 5 release announcement](https://main.vitest.dev/blog/vitest-5), and [migration guide](https://vitest.dev/guide/migration/) | Vitest 5.0 announced 2026-09-03; docs say Vite >=6.4 and Node >=22.12; 4.1 receives important fixes/security backports | Test writing, async behavior, projects, coverage, isolation, filtering and major-version migration | No patch version was pinned in the docs snapshot. The release announcement describes breaking changes; check the installed version and migration notes before applying. |
| [Jest documentation](https://jestjs.io/docs/) | Docs pages displayed Jest 30.5 | Async tests, mock APIs, timers and test execution | Jest setup and TypeScript support vary by transformer and project. Follow the project's selected runtime and release docs. |
| [Testing Library guiding principles](https://testing-library.com/docs/guiding-principles/) | Live docs, no release number displayed | User-visible, semantic, accessible component testing | DOM test environments are not full browsers and cannot prove all browser behavior or accessibility. |
| [Playwright best practices](https://playwright.dev/docs/best-practices) | Live docs, no release number displayed | User-visible assertions, isolation, locators, waits, browser tests | Browser versions, features and APIs are release-sensitive. Verify the installed Playwright and supported browsers. |
| [Testcontainers Node.js guide](https://testcontainers.com/guides/getting-started-with-testcontainers-for-nodejs/) | Live guide; example uses PostgreSQL 13.3, which is an example only | Real dependency containers for integration tests | Example image is not a current version recommendation. Container runtime, image pinning, cleanup and CI availability are environment-specific. |

## Mutation, generative, and contract testing

| Source | Version/status observed | Scope used | Limitations and version notes |
|---|---|---|---|
| [Stryker mutation testing](https://stryker-mutator.io/docs/) and [StrykerJS incremental testing](https://stryker-mutator.io/docs/stryker-js/incremental/) | Live docs; incremental mode available since Stryker 6.2 | Mutant states, mutation score, operator examples, incremental runs | No current package patch was displayed. Incremental accuracy depends on runner test-location reporting and tracked files; inspect the caveats in the installed release docs. |
| [Mutation Testing Elements: mutant states and metrics](https://stryker-mutator.io/docs/mutation-testing-elements/mutant-states-and-metrics/) | Live docs, unversioned | Denominator distinctions, covered-code score, killed/survived/no-coverage states | Scores exclude some error states and depend on tool definitions; never compare scores without the same scope and formula. |
| [Mutation Testing Elements report schema](https://github.com/stryker-mutator/mutation-testing-elements/blob/master/packages/report-schema/src/mutation-testing-report-schema.json) | Live master schema observed with schemaVersion major 1 or 2 accepted; schema itself has no pinned release in this snapshot | Structure and status values supported by analyze_mutations.py | Mutable branch; script rejects unsupported major versions and only reads fields needed for its summary. Pin a release/schema before using in a regulated pipeline. |
| [StrykerJS JSON reporter](https://stryker-mutator.io/docs/stryker-js/plugins/) | Live docs, unversioned | Confirms that the JSON reporter emits the mutation testing report schema | Exact reporter options and file locations depend on StrykerJS version and configuration. |
| [PIT mutation operators](https://pitest.org/quickstart/mutators/) and [mutmut documentation](https://mutmut.readthedocs.io/en/latest/) | Current online docs, no package release fixed in this snapshot | Cross-ecosystem mutation-testing alternatives | PIT mutates JVM bytecode and has its own operator groups; mutmut is Python-specific. Configuration, operators and score semantics differ from Stryker. |
| [fast-check documentation](https://fast-check.dev/) and [4.x release notes](https://fast-check.dev/blog/) | Stable 4.11.0 release dated 2026-12-09; main docs label 5.x as preview and link stable 4.x | JS/TS arbitraries, shrinking and property-based tests | The stable 4.x docs are a separate versioned docs target. Consult installed package docs; do not use preview 5.x APIs for a v4 project. |
| [Hypothesis stateful testing](https://hypothesis.readthedocs.io/en/latest/stateful.html) | Documentation displayed Hypothesis 6.173.2 during consultation | Rule-based state machines, invariants, reproducible counterexamples | Python-specific examples. APIs and defaults may change; the generated tests are not mathematical proofs. |
| [Schemathesis stable docs](https://schemathesis.readthedocs.io/en/stable/) | Stable docs observed support OpenAPI 2.0, 3.0, 3.1, 3.2 and GraphQL | Schema-driven API exploration and edge-case generation | A schema cannot express every semantic invariant, authorization policy, or side effect. Tool behavior evolves; pin package versions. |
| [Pact docs](https://docs.pact.io/) | Current online docs, no single release number | Consumer assumptions, provider verification, contract lifecycle | Contract tests establish compatibility for represented interactions, not full system correctness. Broker and language implementation versions matter. |

## Databases, APIs, and security

| Source | Version/status observed | Scope used | Limitations and version notes |
|---|---|---|---|
| [PostgreSQL constraints](https://www.postgresql.org/docs/current/ddl-constraints.html) and [transaction isolation](https://www.postgresql.org/docs/current/transaction-iso.html) | PostgreSQL 19 docs; supported versions shown 15–19 | Constraint, transaction, locking and isolation semantics | current moves. Pin docs to the project's server version and managed-service behavior; extensions and configuration can differ. |
| [Prisma ORM unit testing](https://www.prisma.io/docs/orm/prisma-client/testing) | Redirected to ORM v7 unit testing | Prisma mock patterns for isolated business logic | A mock does not validate generated SQL, constraints, transaction semantics, migrations, RLS or PostgreSQL mappings. Add real database integration tests for those guarantees. |
| [Prisma ORM integration testing](https://www.prisma.io/docs/orm/v6/prisma-client/testing/integration-testing) | Explicitly versioned v6 page observed | Docker-backed database integration pattern | Do not project v6 setup details onto Prisma 7. Re-check current v7 documentation, adapter and driver configuration. |
| [OWASP Web Security Testing Guide](https://owasp.org/projects/web-security-testing-guide) | v4.2 stable; v5.0 in development | Security test categories and web-app test ideas | Latest-development content is not a stable release. Pin a release in audit evidence. |
| [OWASP ASVS](https://asvs.owasp.org/) | v5.0.0 stable, published 2025-05-30 | Security requirements, verification matrices and release assessment | Requirement identifiers can change between releases; include versioned IDs in traceability. ASVS is not an automatic scanner. |

## Performance, quality gates, and reporting

| Source | Version/status observed | Scope used | Limitations and version notes |
|---|---|---|---|
| [Grafana k6 test types](https://grafana.com/docs/k6/latest/testing-guides/test-types/) and [thresholds](https://grafana.com/docs/k6/latest/using-k6/thresholds/) | Latest documentation, no package patch displayed | Smoke, average-load, stress, soak, spike, breakpoint tests and SLO-derived gates | Threshold examples are illustrative. Workload, environment, coordinated omission, sample size and SUT must be reviewed. |
| [SonarQube Server coverage overview](https://docs.sonarsource.com/sonarqube-server/analyzing-source-code/test-coverage/overview) | Server docs 2026.5 | Importing coverage and execution reports | Product metric definitions and supported formats can differ by version and language plugin. Coverage import does not assess oracle strength. |

## Reading the record

- **Specification-backed facts** are labeled as format, protocol, database, or standard constraints and should link to a pinned release where available.
- **Recommendations** are engineering heuristics that need local judgment, such as preferring semantic assertions or a particular portfolio shape.
- **Context-dependent practices** depend on system risk, runtime, architecture, cost, and team conventions.
- **Hypotheses** are unverified explanations of a failure; keep them separate from observed evidence until tested.
- URLs marked live or unversioned should be rechecked before using their exact APIs or current-version claims.
