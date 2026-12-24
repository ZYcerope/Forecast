# Benchmark protocol
Use the same feature matrix, target, chronological boundaries, and metric implementation for both estimators. Record dataset SHA-256, source revision, dependency versions, CPU, memory, thread count, seed, and configuration digest.
The default development design has eight expanding windows, 90 rows per test window, 14-row embargo, and 540-row minimum history. The final 180-row holdout is separated by a 14-row gap and is accessed once after model selection is frozen.
Measure fit time and prediction latency independently. Warm up once, repeat at least five times, and report median plus interquartile range. Record peak memory where measurable. Never compare timing results across unpinned hardware as though they were controlled.
