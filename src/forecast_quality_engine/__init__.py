"""Compatibility import namespace retained for Forecast Quality Engine users.

New applications should use forecast_update. Both compatibility paths resolve
implementation modules from the historical timber package during the 0.2.x
migration series.
"""
from __future__ import annotations

from pathlib import Path

import timber as _legacy

__version__ = _legacy.__version__
__maintainer__ = _legacy.__maintainer__
__path__ = [str(Path(_legacy.__file__).resolve().parent)]

__all__ = ["__maintainer__", "__version__"]
