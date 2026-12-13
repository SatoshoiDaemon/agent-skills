# Input and output schemas

The CLI uses JSON without third-party dependencies. Results may add fields in future schema versions; consume required fields and preserve `schema_version`.

- [Benchmark result](benchmark-result.schema.json) describes the stable identity and sample fields emitted by `perfkit bench`.
- [Performance budget input](performance-budget-input.schema.json) describes the min/max map consumed by `perfkit budget`.
- [Normalized memory snapshot](normalized-memory-snapshot.schema.json) describes object census input for `perfkit memory --compare`.
- [Efficiency input](efficiency-input.schema.json) defines measured work/resources and optional priced resources.
- [Latency samples](latency-samples.schema.json) is the canonical seconds-based input for `perfkit latency`.
- The [example files](../../examples/README.md) show latency, efficiency, budget metrics, and memory time-series input.
