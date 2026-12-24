"""Chronological validation utilities; never shuffle time-ordered observations."""
from __future__ import annotations
from dataclasses import dataclass
import pandas as pd

@dataclass(frozen=True, slots=True)
class Fold:
    number: int
    train_end: int
    test_start: int
    test_end: int

def expanding_window_folds(rows: int, *, n_splits: int = 8, test_size: int = 90,
                           gap: int = 14, min_train_size: int = 540) -> list[Fold]:
    if n_splits < 2 or test_size < 1 or gap < 0 or min_train_size < 1:
        raise ValueError("invalid temporal validation configuration")
    first = rows - n_splits * test_size
    if first - gap < min_train_size:
        raise ValueError("insufficient observations for requested folds")
    folds=[]
    for i in range(n_splits):
        start=first+i*test_size
        folds.append(Fold(i+1,start-gap,start,start+test_size))
    return folds

def chronological_holdout(rows: int, *, holdout_size: int = 180, gap: int = 14) -> tuple[int,int]:
    boundary=rows-holdout_size-gap
    if holdout_size < 1 or gap < 0 or boundary < 1:
        raise ValueError("insufficient observations for holdout")
    return boundary, boundary+gap
