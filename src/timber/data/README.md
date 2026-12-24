# Data package

This package owns deterministic datasets, ingestion adapters, and input contracts. Public functions are re-exported from the timber.data namespace so existing imports remain stable.

| Subpackage | Responsibility |
|---|---|
| synthetic.py | Seeded benchmark time series |
| contracts/ | Required columns, valid timestamps, finite targets |
| loaders/ | CSV ingestion followed by contract validation |

The package deliberately does not infer missing values, reorder observations silently, or repair duplicate timestamps. Invalid inputs fail close to ingestion.
