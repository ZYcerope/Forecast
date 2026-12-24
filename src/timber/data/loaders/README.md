# Data loaders

Readers convert external files into the canonical research frame and run the shared contract immediately. CSV is implemented first. Parquet support belongs here when its schema and timestamp semantics are defined; warehouse export code is kept separate because it writes analytical archives rather than ingesting training data.
