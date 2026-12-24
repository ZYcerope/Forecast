# Data package

This package owns deterministic datasets, ingestion adapters, input contracts, and point-in-time feature builders. Public interfaces are re-exported from timber.data.

| Subpackage | Responsibility |
|---|---|
| synthetic.py | Seeded benchmark time series |
| contracts/ | Required columns, valid timestamps, finite targets |
| loaders/ | CSV ingestion followed by contract validation |
| features/ | Calendar, lag, and rolling feature builders |

The package deliberately does not infer missing values, reorder observations silently, or repair duplicate timestamps. Invalid inputs fail close to ingestion.
