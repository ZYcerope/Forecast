# Experiment profiles

Experiment profiles are declarative inputs for model family, split geometry, deterministic seeds, and model parameters. The registry validates the schema and calculates a canonical SHA-256 digest. Loading a profile does not start a training run; callers must explicitly apply the validated values.
