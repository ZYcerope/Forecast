"""Strict chronological validation utilities.

Fold indexes are zero-based and end-exclusive. The embargo gap is excluded
from both training and the following test window.
"""
from __future__ import annotations

from collections.abc import Sequence
from dataclasses import asdict, dataclass
from numbers import Integral


@dataclass(frozen=True, slots=True)
class Fold:
    number: int
    train_end: int
    test_start: int
    test_end: int

    @property
    def train_rows(self) -> int:
        return self.train_end

    @property
    def embargo_rows(self) -> int:
        return self.test_start - self.train_end

    @property
    def test_rows(self) -> int:
        return self.test_end - self.test_start

    def to_dict(self) -> dict[str, int]:
        return asdict(self)


def _integer(value: object, name: str, *, minimum: int) -> int:
    if isinstance(value, bool) or not isinstance(value, Integral):
        raise ValueError(f"{name} must be an integer")
    normalized = int(value)
    if normalized < minimum:
        raise ValueError(f"{name} must be at least {minimum}")
    return normalized


def expanding_window_folds(
    rows: int,
    *,
    n_splits: int = 8,
    test_size: int = 90,
    gap: int = 14,
    min_train_size: int = 540,
) -> list[Fold]:
    """Build expanding folds without shuffling, overlap, or embargo leakage."""
    row_count = _integer(rows, "rows", minimum=1)
    split_count = _integer(n_splits, "n_splits", minimum=2)
    width = _integer(test_size, "test_size", minimum=1)
    embargo = _integer(gap, "gap", minimum=0)
    minimum_history = _integer(min_train_size, "min_train_size", minimum=1)

    first_test_start = row_count - split_count * width
    first_train_end = first_test_start - embargo
    if first_train_end < minimum_history:
        raise ValueError("insufficient observations for requested folds")

    folds: list[Fold] = []
    for index in range(split_count):
        start = first_test_start + index * width
        fold = Fold(
            number=index + 1,
            train_end=start - embargo,
            test_start=start,
            test_end=start + width,
        )
        if fold.train_end < minimum_history or fold.test_end > row_count:
            raise ValueError("fold plan violates training or row-count boundaries")
        folds.append(fold)

    validate_fold_plan(folds, row_count, minimum_train_size=minimum_history, gap=embargo)
    return folds


def validate_fold_plan(
    folds: Sequence[Fold],
    rows: int,
    *,
    minimum_train_size: int = 1,
    gap: int = 0,
) -> None:
    """Raise when a supplied fold sequence is not chronological and disjoint."""
    row_count = _integer(rows, "rows", minimum=1)
    minimum = _integer(minimum_train_size, "minimum_train_size", minimum=1)
    embargo = _integer(gap, "gap", minimum=0)
    if not folds:
        raise ValueError("fold plan must not be empty")

    previous_test_end = 0
    for expected_number, fold in enumerate(folds, start=1):
        if not isinstance(fold, Fold):
            raise TypeError("fold plan entries must be Fold instances")
        if fold.number != expected_number:
            raise ValueError("fold numbers must be consecutive and one-based")
        if fold.train_end < minimum:
            raise ValueError("fold training history is below minimum_train_size")
        if fold.test_start - fold.train_end != embargo:
            raise ValueError("fold embargo does not match configured gap")
        if fold.test_start < fold.train_end or fold.test_end <= fold.test_start:
            raise ValueError("fold boundaries are invalid")
        if fold.test_end > row_count:
            raise ValueError("fold test window exceeds row count")
        if expected_number > 1 and fold.test_start < previous_test_end:
            raise ValueError("test windows must be ordered and non-overlapping")
        previous_test_end = fold.test_end


def chronological_holdout(
    rows: int,
    *,
    holdout_size: int = 180,
    gap: int = 14,
) -> tuple[int, int]:
    """Return development_end and holdout_start for a sealed final holdout."""
    row_count = _integer(rows, "rows", minimum=1)
    width = _integer(holdout_size, "holdout_size", minimum=1)
    embargo = _integer(gap, "gap", minimum=0)
    development_end = row_count - width - embargo
    if development_end < 1:
        raise ValueError("insufficient observations for holdout")
    return development_end, development_end + embargo
