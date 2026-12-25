import pandas as pd

from timber.training import _dataset_fingerprint


def test_dataset_fingerprint_is_deterministic():
    frame = pd.DataFrame(
        {"date": pd.to_datetime(["2026-01-01", "2026-01-02"]), "target": [1.0, 2.0]}
    )
    assert _dataset_fingerprint(frame) == _dataset_fingerprint(frame.copy())


def test_dataset_fingerprint_includes_column_names_and_dtypes():
    original = pd.DataFrame({"date": ["a", "b"], "target": [1, 2]})
    renamed = original.rename(columns={"target": "value"})
    typed = original.assign(target=original["target"].astype("float64"))
    assert _dataset_fingerprint(original) != _dataset_fingerprint(renamed)
    assert _dataset_fingerprint(original) != _dataset_fingerprint(typed)
