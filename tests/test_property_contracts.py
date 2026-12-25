from hypothesis import given, settings, strategies as st

from timber.validation import expanding_window_folds


@given(
    min_train=st.integers(min_value=1, max_value=500),
    gap=st.integers(min_value=0, max_value=30),
    splits=st.integers(min_value=2, max_value=8),
    width=st.integers(min_value=1, max_value=40),
)
@settings(max_examples=100, deadline=None)
def test_expanding_window_fold_invariants(min_train, gap, splits, width):
    rows = min_train + gap + splits * width
    folds = expanding_window_folds(
        rows,
        n_splits=splits,
        test_size=width,
        gap=gap,
        min_train_size=min_train,
    )

    assert len(folds) == splits
    assert folds[0].train_end >= min_train
    for index, fold in enumerate(folds):
        assert fold.number == index + 1
        assert fold.test_start - fold.train_end == gap
        assert fold.test_end - fold.test_start == width
        assert fold.test_end <= rows
        if index:
            assert folds[index - 1].test_end == fold.test_start
            assert fold.train_end >= folds[index - 1].train_end
