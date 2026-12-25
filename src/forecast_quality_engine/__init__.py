"""Canonical Python import namespace for Forecast Quality Engine.

The historical timber namespace remains available in the 0.2.x compatibility
series. Both namespaces use the same source package layout, so optional
integrations are still imported only when requested.
"""
from __future__ import annotations

from pathlib import Path

import timber as _legacy

__version__ = _legacy.__version__
__maintainer__ = _legacy.__maintainer__

# Reuse the implementation path without eagerly importing optional integrations.
__path__ = [str(Path(_legacy.__file__).resolve().parent)]

__all__ = ["__maintainer__", "__version__"]
