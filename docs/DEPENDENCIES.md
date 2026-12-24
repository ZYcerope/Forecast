# Dependency policy — 24 December 2026
Python 3.14.11 is the target interpreter. XGBoost 3.5.0 and scikit-learn 1.10.0 have December 2026 release evidence; Rust stable is 1.100.1. LightGBM is constrained to the 4.7 release line. Python owns the canonical runtime. Rust and C++ are optional.
Resolve exact platform wheels, pin hashes, and run CI before a release. Version ranges are compatibility declarations, not a lockfile. Do not infer that a package is available on every OS or architecture without checking wheel/build support.
