# Perfkit examples

Run from the skill directory with Python 3.10 or newer:

```sh
python scripts/perfkit.py inspect
python scripts/perfkit.py bench --warmup 1 --runs 5 --timeout 10 --output baseline.json -- python -c 'sum(range(10000))'
python scripts/perfkit.py compare baseline.json candidate.json --min-change-pct 3
python scripts/perfkit.py latency examples/latencies.json
python scripts/perfkit.py capacity little --rate 40 --time 0.25
python scripts/perfkit.py capacity workers --rate 80 --service-seconds 0.02 --target-utilization 0.7
python scripts/perfkit.py budget examples/limits.json examples/metrics.json
python scripts/perfkit.py efficiency examples/efficiency.json
python scripts/perfkit.py profile examples/stacks.folded
python scripts/perfkit.py memory examples/memory.csv
```

Output is JSON on stdout; `--output PATH` also saves it. `bench` starts fresh child processes and discards their stdout/stderr; saved argv redacts common credential flags, so review or replace placeholders before sharing/replaying. `compare` expects sample arrays such as `samples_seconds`. CSV latency input requires a `latency_seconds` header and is already in seconds; JSON samples and values use the unit selected by `--unit`.

## Input files

- [latencies.json](latencies.json): sample array in seconds.
- [stacks.folded](stacks.folded): collapsed stack weights.
- [memory.csv](memory.csv): RSS series in bytes with strictly increasing elapsed seconds.
- [limits.json](limits.json) and [metrics.json](metrics.json): budget rules and metric values.
- [efficiency.json](efficiency.json): useful work and resource counters.

These fixtures are small format examples, not reference performance results.
