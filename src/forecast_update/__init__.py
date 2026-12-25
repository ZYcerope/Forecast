"""Canonical import namespace for Forecast Update.

Implementation modules remain in the historical source tree during the
0.2.x migration period. This compatibility layer exposes them lazily through
the canonical package path and does not eagerly import model backends.
"""
from __future__ import annotations

from pathlib import Path

import timber as _legacy

__version__ = _legacy.__version__
__maintainer__ = _legacy.__maintainer__
__path__ = [str(Path(_legacy.__file__).resolve().parent)]

__all__ = ["__maintainer__", "__version__"]
