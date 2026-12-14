# Evidence and source of truth

Use this reference for audits, factual writing, conflict resolution, and
independent review. A source is authoritative only for the question it can
actually answer. Prefer the narrowest direct evidence and record its scope.

## Evidence classes

Keep these claims distinct in reports, evidence maps, and prose:

| Class | Meaning | Useful evidence | Does not establish by itself |
| --- | --- | --- | --- |
| Implemented behavior | Behavior present in the current implementation. | Code path, runtime configuration, schema, deployed build when authorized. | Intended behavior, tested behavior, or behavior in another revision. |
| Tested behavior | A test or check asserts an outcome. | Test case, fixture, command and result, CI run revision. | All production behavior or completeness beyond the test's scope. |
| Documented guarantee | A project explicitly promises a property to a consumer or operator. | Accepted contract, policy, decision, maintained reference. | Implementation conformance. Verify it separately. |
| Architectural intent | A proposed or accepted design and its constraints. | Accepted ADR/RFC, reviewed architecture note. | That the implementation has reached the target state. |
| Observed behavior | A result observed in a specified run or environment. | Reproducible command, logs, test output, timestamp, environment/version. | General behavior in other environments or future revisions. |
| Hypothesis | An explanation or prediction not yet verified. | Reasoned inference with stated premises. | A confirmed defect or contractual fact. |
| Historical information | A fact about a prior revision or lifecycle state. | Commit, release, archived decision, dated incident record. | Current behavior. |

One statement can have more than one evidence class, but label the distinction.
For example, an accepted API guarantee can be documented and tested while
implementation evidence still shows a mismatch.

## Locate canonical sources

For each claim, identify the source that owns its semantics. Typical priorities
depend on the domain:

- **Reachable API behavior:** routing and middleware, request/response schema,
  integration tests, and external contract. A route declaration alone may omit
  authorization or error behavior.
- **Persistence and invariants:** deployed migration lineage and current schema,
  constraints, transaction paths, RLS or policy definitions, and tests. ORM
  models may not describe database defaults, triggers, or legacy data.
- **Configuration:** the parser and defaults, checked-in examples, deployment
  manifests, and secret/configuration ownership. Avoid reading or printing secret
  values.
- **Commands:** package scripts, CLI parser/help, build definitions, CI, and
  scripts. Verify working directory, runtime version, required environment,
  effects, and expected result.
- **Operations:** current deployment topology and access controls, actual
  runbooks and recovery mechanisms, observed signals, and relevant operational
  decisions. Do not claim a rollback or restore path exists unless it is usable.
- **Historical intent:** accepted decision and Git history at the relevant
  revision. A commit message is context, not proof that a proposed rationale was
  agreed or remains valid.
- **Generated reference:** the declared source schema, generator version/config,
  and output. Follow the generator pipeline to the editable input.

No universal precedence rule resolves every contradiction. Record the exact
conflicting claims, revisions, and sources; identify the owner or test needed to
resolve the authority question. Do not silently rewrite a user-facing guarantee
to match an apparent implementation defect.

## Evidence map

Use [the evidence-map template](../assets/templates/evidence-map.json) when
traceability helps an audit, migration, security review, or complex integration.
Each claim should have a stable ID, exact statement, classification, status,
source references, and revision context. References may target files, symbols,
schemas, tests, configurations, accepted decisions, Git revisions, or execution
results. Include a symbol or line only when it materially improves retrieval;
line numbers are fragile across edits.

Map claims that are disputed, high-impact, costly to re-investigate, or likely
to drift. Do not require citations for every sentence of ordinary public prose.
Prefer a page-level “verified against” note or a small number of meaningful
links when detailed per-claim mapping adds more maintenance burden than value.

## Investigation record

For a material finding, preserve:

1. Claim or conflict, with status such as confirmed, possible, historical,
   unknown, or recommendation.
2. The document path and relevant section.
3. The source path, contract, test, decision, or Git revision inspected.
4. What that source proves, and what it does not prove.
5. Whether evidence was directly inspected, executed, inferred, or reported by
   another investigator.
6. Any owner, environment, version, or date required to resolve the issue.

For execution evidence, include the command, working directory, relevant tool
version, exit status, and sanitized result. Never include credentials, tokens,
private data, or raw logs that expose sensitive values.

## Git and change windows

When an audit spans edits, pin the source revision at its start. Before writing
or final review, check for changes to relevant code, contracts, tests, and docs.
If the source changed, inspect the affected evidence again and distinguish
findings for the old and new revisions. A commit hash identifies a snapshot; it
does not itself validate a fact.

Use targeted history when it answers a real question: `git log -- path`,
`git blame`, or a bounded diff. History can explain a removal or show a past
contract, but do not treat an old note or unmerged proposal as current authority.

## Tool use

`doc_tool.py evidence` validates the structure and local references in the JSON
evidence-map format. It does not prove a claim. `doc_tool.py inventory` and
`graph` help discover documents and links. See
[`scripts/README.md`](../scripts/README.md) for supported formats and limits.
