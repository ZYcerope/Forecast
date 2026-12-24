# Data feature builders

This package owns the implementation of point-in-time features. Calendar fields are derived from validated timestamps. Lag and rolling statistics shift the target before computing historical windows, so the current target is not included in its own predictors.

Add new feature families here, document their availability time, and include tests that prove the feature does not read future or contemporaneous target values. The legacy timber.features namespace re-exports these functions for compatibility.
