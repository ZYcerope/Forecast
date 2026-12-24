"""Strict chronological validation utilities with zero-based, end-exclusive indices."""
from __future__ import annotations

from dataclasses import asdict, dataclass


def _integer_at_least(value: object, *, name: str, minimum: int) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < minimum:
        raise ValueError(f"{name} must be an integer greater than or equal to {minimum}")
    return value


@dataclass(frozen=True, slots=True)
class Fold:
    """One expanding-window fold with explicit half-open array boundaries."""

    number: int
    train_end: int
    test_start: int
    test_end: int

    def __post_init__(self) -> None:
        _integer_at_least(self.number, name="number", minimum=1)
        _integer_at_least(self.train_end, name="train_end", minimum=1)
        _integer_at_least(self.test_start, name="test_start", minimum=1)
        _integer_at_least(self.test_end, name="test_end", minimum=2)
        if self.test_start < self.train_end:
            raise ValueError("test_start cannot precede train_end")
        if self.test_end <= self.test_start:
            raise ValueError("test_end must be greater than test_start")

    @property
    def gap(self) -> int:
        """Number of embargoed rows between training and validation."""
        return self.test_start - self.train_end

    @property
    def test_size(self) -> int:
        """Number of observations in the validation window."""
        return self.test_end - self.test_start

    def as_dict(self) -> dict[str, int]:
        return asdict(self)


def expanding_window_folds(
    rows: int,
    *,
    n_splits: int = 8,
    test_size: int = 90,
    gap: int = 14,
    min_train_size: int = 540,
) -> list[Fold]:
    """Build non-overlapping validation windows with an expanding train set.

    A fold trains on [0, train_end), embargoes [train_end, test_start), then
    validates on [test_start, test_end). The final test boundary equals rows.
    """
    _integer_at_least(rows, name="rows", minimum=1)
    _integer_at_least(n_splits, name="n_splits", minimum=2)
    _integer_at_least(test_size, name="test_size", minimum=1)
    _integer_at_least(gap, name="gap", minimum=0)
    _integer_at_least(min_train_size, name="min_train_size", minimum=1)

    validation_rows = n_splits * test_size
    first_test_start = rows - validation_rows
    first_train_end = first_test_start - gap
    if first_train_end < min_train_size:
        required = min_train_size + gap + validation_rows
        raise ValueError(
            f"insufficient observations: need at least {required}, received {rows}"
        )

    return [
        Fold(
            number=index + 1,
            train_end=first_test_start + index * test_size - gap,
            test_start=first_test_start + index * test_size,
            test_end=first_test_start + (index + 1) * test_size,
        )
        for index in range(n_splits)
    ]


def chronological_holdout(
    rows: int,
    *,
    holdout_size: int = 180,
    gap: int = 14,
    min_development_size: int = 1,
) -> tuple[int, int]:
    """Return development_end and holdout_start as half-open boundaries.

    The gap interval is excluded from fitting and scoring. Holdout observations
    begin at holdout_start and continue through rows.
    """
    _integer_at_least(rows, name="rows", minimum=1)
    _integer_at_least(holdout_size, name="holdout_size", minimum=1)
    _integer_at_least(gap, name="gap", minimum=0)
    _integer_at_least(min_development_size, name="min_development_size", minimum=1)

    development_end = rows - holdout_size - gap
    if development_end < min_development_size:
        required = min_development_size + holdout_size + gap
        raise ValueError(
            f"insufficient observations for holdout: need at least {required}, received {rows}"
        )
    return development_end, development_end + gap
