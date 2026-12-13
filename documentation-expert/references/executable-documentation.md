# Executable documentation and example validation

Examples reduce the gap between explanation and use only when their scope,
dependencies, and effects are understood. A valid snippet can still be
incorrect for the product, unsafe to run, or incomplete for a new reader.

## Make examples maintainable

Every important example should identify language/tool version when relevant,
prerequisites, working directory, inputs, expected result, and side effects.
Keep secrets as placeholders. Prefer small deterministic fixtures and commands
that can be run locally without external services. Mark omitted setup and output
as such instead of presenting them as observed.

When a project supports doctests, contract tests, or runnable docs, use its
existing harness. Avoid a second test runner if the current one can own the
example. Pin dependencies or provide a supported environment file when version
differences change behavior. Report the exact command, version, revision, and
result for a verified example.

## Classify effects before execution

Classify an example at least as:

- **pure/no mutation:** bounded local computation with no filesystem or network
  effects;
- **local read:** reads a local fixture or non-sensitive local state;
- **local write:** modifies only a disposable temporary workspace;
- **external read/cost:** contacts a service, account, API, or metered resource;
- **external mutation:** changes a remote environment or shared resource;
- **destructive/high impact:** deletes, migrates, rotates, deploys, changes
  production, or can irreversibly affect data;
- **unknown:** effects cannot be determined.

Do not execute external, destructive, costly, production-targeted, secret-bearing,
or unknown examples automatically. Do not infer safety from a command name or
from examples being “read-only”; reads may reveal sensitive information or
incur cost.

## Validation ladder

1. Parse or lint syntax (JSON parsing, Python AST, shell syntax check).
2. Resolve local imports, schema references, package versions, paths, and
   declared fixtures.
3. Run safe tests in a disposable environment with a timeout and controlled
   dependencies.
4. Use a project integration environment only when authorized and the effects
   are understood.
5. Mark external or high-impact examples `not verified` unless an authorized,
   safe validation method exists.

The local example validator never executes Python, SQL, YAML, or arbitrary
shell. Its optional `--execute-safe` mode allows only narrowly parsed, benign
`echo`, `printf`, or `pwd` commands explicitly marked `effect=none`; all other
blocks are syntax-checked where possible or reported as not verifiable. It uses
a temporary working directory and timeout, but it is not a general sandbox.
Never expand its allowlist to enable arbitrary examples.

## Report

For every candidate, record source file/line, language, classification, method,
result, timeout/dependency limits, and whether behavior remains unverified.
Missing languages and unsupported environments should be visible, not silently
dropped. See [tool support](../scripts/README.md#example-validator).
