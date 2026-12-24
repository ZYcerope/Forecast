"""Population stability index with reference-defined quantile buckets."""
from __future__ import annotations
import numpy as np

def population_stability_index(reference, current, *, bins: int = 10, epsilon: float = 1e-6) -> float:
    ref = np.asarray(reference, dtype=float).reshape(-1)
    cur = np.asarray(current, dtype=float).reshape(-1)
    if ref.size == 0 or cur.size == 0:
        raise ValueError("reference and current samples must be non-empty")
    if not np.isfinite(ref).all() or not np.isfinite(cur).all():
        raise ValueError("samples must contain finite values")
    if not isinstance(bins, int) or bins < 2:
        raise ValueError("bins must be an integer greater than or equal to two")
    if not np.isfinite(epsilon) or epsilon <= 0:
        raise ValueError("epsilon must be finite and positive")
    edges = np.unique(np.quantile(ref, np.linspace(0.0, 1.0, bins + 1)))
    if edges.size < 2:
        edges = np.array([ref[0] - 1.0, ref[0] + 1.0])
    edges[0] = -np.inf
    edges[-1] = np.inf
    ref_counts, _ = np.histogram(ref, bins=edges)
    cur_counts, _ = np.histogram(cur, bins=edges)
    ref_share = np.maximum(ref_counts / ref.size, epsilon)
    cur_share = np.maximum(cur_counts / cur.size, epsilon)
    ref_share /= ref_share.sum()
    cur_share /= cur_share.sum()
    return float(np.sum((cur_share - ref_share) * np.log(cur_share / ref_share)))
