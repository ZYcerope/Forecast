"""Data generation, validation, ingestion, scanning, and feature interfaces."""
from .synthetic import make_series
from .contracts.schema import validate_frame, validate_columns
from .features import add_lag_features, build_features
from .scan import collect_dataset, scan_dataset

__all__ = [
    "add_lag_features",
    "build_features",
    "collect_dataset",
    "make_series",
    "scan_dataset",
    "validate_columns",
    "validate_frame",
]
