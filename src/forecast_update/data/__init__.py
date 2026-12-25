"""Data generation, validation, ingestion, and point-in-time feature interfaces."""
from .synthetic import make_series
from .contracts.schema import validate_frame, validate_columns
from .features import add_lag_features, build_features

__all__ = [
    "add_lag_features",
    "build_features",
    "make_series",
    "validate_columns",
    "validate_frame",
]
