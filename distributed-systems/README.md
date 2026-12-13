# Distributed Systems Engineering

Independent Agent Skill for reasoning about distributed-system design, implementation, review, diagnosis, and validation. The skill prioritizes explicit invariants and failure assumptions, and includes deterministic local models that need only Python 3.10 or later.

## Quick start

Read SKILL.md first. To run an example without installing packages:

    cd scripts
    python -m ds_tools fault-sim --input ../examples/fault-sim.json

The other command names and their input schemas are documented in scripts/README.md. Run the regression suite from this directory with:

    python -m unittest discover -s tests -v

The simulations help explore selected finite scenarios. They are not proofs and do not reproduce a production broker, database, network stack, or consensus implementation.

## Contents

- references/: progressive technical background and decision procedure.
- assets/patterns/ and assets/antipatterns/: searchable conditional catalog.
- scripts/ds_tools/: standard-library JSON command line models.
- examples/: deterministic fixtures, one for each tool.
- tests/: regression tests for modeled behavior and invalid input.
- evaluations/: scenarios and reasoning rubric.
- SOURCES.md: attribution, source classes, and license notes.
