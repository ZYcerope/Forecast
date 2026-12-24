# Data contracts

The contract layer validates required fields and temporal invariants before features or models are built. The current public contract requires a unique, non-null, monotonically increasing date column and a finite numeric target column. Add new schemas here rather than scattering column checks through training code.
