# Property-based testing

Property-based testing generates many inputs and checks a stated property. For TypeScript, fast-check is the primary reference here; for Python and stateful examples, Hypothesis is complementary. These tools find counterexamples and shrink them; they do not prove correctness.

## Workflow

1. State a property independently of the implementation.
2. Define valid input domains and invariants; avoid generating mostly meaningless inputs.
3. Build generators or arbitraries that respect the domain while still targeting boundaries, unusual Unicode, empty values and large structures.
4. Run with reproducible seed/settings and record failures.
5. Inspect the minimized counterexample and decide whether it is a product defect, a bad property, or an invalid generated input.
6. Add a named example regression when it documents an important failure; keep the generative property if it covers a wider meaningful space.

Avoid filters that discard most generated values. Prefer constrained generators or dependent generation so the tool spends effort on valid, high-value cases.

## Useful properties

| Property | Example | Preconditions to state |
|---|---|---|
| Round-trip | decode(encode(value)) equals value | Encoding is lossless for the chosen domain and canonicalization is defined |
| Idempotency | normalize(normalize(x)) equals normalize(x) | Normalization has no time- or state-dependent side effects |
| Commutativity | a+b equals b+a | Operation is truly commutative for values and rounding rules |
| Associativity | (a+b)+c equals a+(b+c) | Floating-point or currency rounding does not invalidate it |
| Conservation | balances before equal balances after plus fees | No mint/burn path and all affected accounts are included |
| Monotonicity | increasing a quota does not reduce eligibility | Other conditions are held fixed |
| Ordering | comparator ordering is transitive and stable | A tie-break and locale policy are specified |
| Serialization consistency | persisted value reads back to its canonical representation | Round-trip normalization is defined |
| State transition validity | every generated command leaves invariants true | The model represents valid preconditions and error behavior |

## Example

For a canonicalizer, generate Unicode strings with combining marks, whitespace, case variants, and empty values. Assert idempotence and any documented equivalence relation. If normalization is lossy, do not assert raw round-trip equality. Use a separate example test for a known boundary such as a locale-specific case mapping.

## Stateful and model-based properties

When correctness depends on sequences, define commands, preconditions, a small reference model and invariants checked after every step. Generate operations such as create, update, cancel, retry and duplicate delivery. Keep the model simpler and more declarative than production. Hypothesis state machines are Python-specific; fast-check also supports model-based command sequences in JS/TS. Check the exact installed APIs.

Counterexamples should be reproducible. Preserve the seed, shrink path or minimized operation sequence and environment. A fixed seed can improve regression reproduction but should not be mistaken for broad sampling.
