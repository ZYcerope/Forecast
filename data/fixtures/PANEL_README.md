# Panel fixture

This 8,000-row, four-entity synthetic panel fixture is intended for future grouped-time validation and data-contract tests. The current default trainer is single-series and does not silently treat this file as an ordinary time series. A valid panel experiment must specify whether deployment generalizes to future timestamps for known entities, unseen entities, or both, and must build a split manifest that enforces that target estimand.
