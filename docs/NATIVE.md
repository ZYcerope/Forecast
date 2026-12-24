# Native components
Python is the primary training, data, reporting, and API implementation. Rust and C++ implement narrow reference kernels for temporal fold boundaries and regression metrics. They are not alternative model-training stacks.
Promotion requires contract parity, boundary tests, profiling on pinned hardware, sanitizer coverage, a fallback path, and a named maintainer. Native code is optional and must never silently change Python results.
