"""Compatibility import shim for the earlier Forecast Quality Engine path."""
from forecast_update import __maintainer__, __version__
from forecast_update import __path__ as _implementation_path

__all__ = ["__maintainer__", "__version__"]
__path__ = list(_implementation_path)
