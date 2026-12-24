# Feature engineering

Calendar features are derived only from the timestamp. Lag and rolling features shift the target before aggregation, preventing the current observation from entering its own predictors. Keep availability assumptions explicit when adding external regressors. New feature families belong in their own modules and must include a leakage-focused test.
