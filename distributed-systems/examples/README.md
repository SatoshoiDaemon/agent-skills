# Reproducible examples

Run all examples from the scripts directory:

    python -m ds_tools fault-sim --input ../examples/fault-sim.json
    python -m ds_tools queue-sim --input ../examples/queue-sim.json
    python -m ds_tools idempotency --input ../examples/idempotency.json
    python -m ds_tools consistency --input ../examples/consistency.json
    python -m ds_tools partitioning --input ../examples/partitioning.json
    python -m ds_tools retry --input ../examples/retry.json
    python -m ds_tools capacity --input ../examples/capacity.json
    python -m ds_tools state-machine --input ../examples/state-machine.json
    python -m ds_tools failure-matrix --input ../examples/failure-matrix.json

The randomized examples set explicit seeds. To vary one, edit its seed and compare the output. The examples illustrate tool schemas and selected failure schedules; they are not production workload profiles or proof artifacts.
