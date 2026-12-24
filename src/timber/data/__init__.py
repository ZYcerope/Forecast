"""Public data interfaces; implementations live in focused subpackages."""
from .synthetic import make_series
from .contracts.schema import validate_frame, validate_columns

__all__ = ["make_series", "validate_columns", "validate_frame"]
