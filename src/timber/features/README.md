# Feature compatibility namespace

Feature implementations now live under timber.data.features so ingestion contracts and point-in-time feature construction are grouped together. This small package preserves the existing "from timber.features import ..." import path for callers using the earlier interface. New code should import feature builders from timber.data or timber.data.features.
