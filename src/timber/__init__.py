"""Compatibility import shim for installations using the former module path.

The maintained implementation lives in forecast_update. The package path is
redirected so legacy imports resolve the canonical source without duplicating
implementation files.
"""
from forecast_update import __maintainer__, __version__
from forecast_update import __path__ as _implementation_path

__all__ = ["__maintainer__", "__version__"]
__path__ = list(_implementation_path)
