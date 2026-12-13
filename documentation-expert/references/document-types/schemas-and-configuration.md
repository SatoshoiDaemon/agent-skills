# Schemas and configurable systems

## Data schemas

**Use when:** consumers create, validate, store, exchange, migrate, or interpret
structured data.

**Suggested structure:** schema ID and dialect/version; purpose and owner;
field/type/requiredness/constraints; defaults and nullability; examples; version
and compatibility; validation behavior; migration/deprecation; security and
privacy notes; links to producers and consumers.

**Example:** `{"account_id":"acct_example","status":"pending"}` is a
valid illustrative payload only if the named schema accepts those fields and
the account status is part of its contract.

**Quality:** distinguish schema rules from application validation and database
constraints; explain formats, unknown-field behavior, defaults, and semantic
invariants; version the dialect and references; provide valid and invalid
fixtures when useful. **Avoid:** hand-maintaining a prose field list that merely
duplicates a canonical schema or implying a schema catches every semantic
violation. **Validate:** run the exact dialect validator, validate fixtures,
check `$ref` resolution and compatibility, and compare with actual serializers,
database constraints, and tests. A schema passing validation does not prove
that producers/consumers honor it.

## Configuration and environment

**Use when:** operators, developers, or deploy systems need to set values that
change runtime behavior.

**Suggested structure:** name; purpose; type; required/optional; default; valid
range/enum; source of value; precedence; scope/environment; secret handling;
restart/reload requirement; failure mode; example placeholder; removal/deprecation
policy.

**Example entry:** `ACCOUNT_REGION` — optional string, defaults to `local`,
loaded at process start, and is not a secret. This shape is illustrative; verify
every field against the actual parser.

**Quality:** each documented key exists in the parser or deployment contract;
document effective defaults, interactions, and precedence; use placeholders for
secrets; say where a value belongs and who may access it. **Avoid:** exposing
real values, maintaining undocumented aliases, describing an example file as
complete without verification, or treating an environment variable name match
as proof of equivalent semantics. **Validate:** compare parser/schema, sample
env files, manifests, deployment definitions, and tests; check example values
are safe and parse; never print secrets during verification.

## Extensible or plugin configuration

**Use when:** users add plugins, extensions, providers, or runtime-configurable
components.

**Suggested structure:** extension point and lifecycle; discovery/registration;
manifest/schema; capabilities and permissions; version compatibility;
configuration; failure isolation; diagnostics; example extension; security
review; deprecation and upgrade rules.

**Example:** “A provider registers `name`, `apiVersion`, and `initialize`; the
host rejects unsupported `apiVersion` before calling provider code.” This is a
sample of the contract detail to capture, not a claim about a particular host.

**Quality:** state stable versus experimental hooks, trust boundary, resource
limits, event ordering, error propagation, and compatibility expectations.
**Avoid:** describing internal hooks as supported APIs or encouraging arbitrary
code loading without explaining trust and isolation. **Validate:** extension
fixtures, schema and compatibility checks, install/enable/disable workflow,
failure cases, and access-control tests. Generated schema reference should come
from its declared source.
