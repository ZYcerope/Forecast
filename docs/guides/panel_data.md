# Panel data and group-aware validation

## Fixture status

`data/fixtures/panel_horizon_8000.csv` contains four synthetic entities and 8,000 rows. It is a fixture for schema and future panel-validation work, not a drop-in replacement for the single-series demo.

## Required estimands

- Future observations for known entities.
- New entities at future timestamps.
- Both new entities and future timestamps.

These are different generalization questions and require different split strategies. A global timestamp split alone may not prevent entity leakage through static metadata or aggregates. Group identifiers must be treated as identifiers, not numeric magnitudes.

## Acceptance gate

A panel trainer is not considered implemented until tests cover entity overlap, timestamp boundaries, missing entity periods, late-arriving records, and feature availability. Do not report panel benchmark scores before that gate passes.
