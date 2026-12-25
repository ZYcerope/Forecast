"""Deterministic synthetic time-series generator for tests and demonstrations."""
from __future__ import annotations
import numpy as np
import pandas as pd
from .contracts.schema import validate_frame

def make_series(rows: int = 2184, seed: int = 20261224) -> pd.DataFrame:
    if rows < 700:
        raise ValueError("rows must be at least 700 for the default validation design")
    rng = np.random.default_rng(seed)
    t = np.arange(rows)
    weekly = np.sin(2 * np.pi * t / 7)
    annual = np.sin(2 * np.pi * t / 365.25)
    trend = 0.0015 * t
    promotion = (rng.random(rows) < 0.08).astype(float)
    temperature = 18 + 9 * np.sin(2 * np.pi * t / 365.25) + rng.normal(0, 2, rows)
    regime = (t > int(rows * 0.72)).astype(float)
    target = np.maximum(
        0,
        100 + trend * 20 + 8 * weekly + 12 * annual + 17 * promotion
        - 0.7 * temperature + 10 * regime + rng.normal(0, 5, rows),
    )
    frame = pd.DataFrame({
        "date": pd.date_range("2020-01-01", periods=rows, freq="D"),
        "trend": trend,
        "weekly_sin": weekly,
        "annual_sin": annual,
        "promotion": promotion,
        "temperature": temperature,
        "regime": regime,
        "target": target,
    })
    validate_frame(frame)
    return frame
