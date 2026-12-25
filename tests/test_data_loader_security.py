from pathlib import Path

import pandas as pd
import pytest

from timber.data.loaders.csv import read_csv_frame


def _csv(path: Path, rows: int = 2):
    pd.DataFrame(
        [
            {"date": f"2026-01-{i + 1:02d}", "target": i + 1}
            for i in range(rows)
        ]
    ).to_csv(path, index=False)


def test_csv_loader_schema_and_values(tmp_path):
    path = tmp_path / "input.csv"
    _csv(path)
    frame = read_csv_frame(path)
    assert frame["target"].tolist() == [1, 2]
    assert frame["date"].is_monotonic_increasing


def test_csv_loader_custom_column_names(tmp_path):
    path = tmp_path / "input.csv"
    pd.DataFrame({"observed": ["2026-01-01"], "value": [5]}).to_csv(path, index=False)
    result = read_csv_frame(path, date_column="observed", target_column="value")
    assert list(result.columns) == ["date", "target"]


def test_csv_loader_size_and_row_limits(tmp_path):
    path = tmp_path / "input.csv"
    _csv(path, 3)
    with pytest.raises(ValueError, match="byte limit"):
        read_csv_frame(path, max_bytes=8)
    with pytest.raises(ValueError, match="row limit"):
        read_csv_frame(path, max_rows=2)


def test_csv_loader_duplicate_header_and_column_limits(tmp_path):
    duplicate = tmp_path / "duplicate.csv"
    duplicate.write_text("date,target,target\n2026-01-01,1,2\n", encoding="utf-8")
    with pytest.raises(ValueError, match="unique"):
        read_csv_frame(duplicate)

    wide = tmp_path / "wide.csv"
    wide.write_text("date,target,extra\n2026-01-01,1,2\n", encoding="utf-8")
    with pytest.raises(ValueError, match="column limit"):
        read_csv_frame(wide, max_columns=2)


def test_csv_loader_rejects_symlinks_and_directories(tmp_path):
    source = tmp_path / "source.csv"
    _csv(source)
    link = tmp_path / "link.csv"
    try:
        link.symlink_to(source)
    except OSError:
        pytest.skip("symlink creation is unavailable")
    with pytest.raises(ValueError, match="symbolic link"):
        read_csv_frame(link)
    with pytest.raises((ValueError, IsADirectoryError, PermissionError)):
        read_csv_frame(tmp_path)


def test_csv_loader_rejects_renaming_collisions(tmp_path):
    path = tmp_path / "collision.csv"
    path.write_text(
        "date,observed,target\n2026-01-01,2026-01-02,1\n",
        encoding="utf-8",
    )
    with pytest.raises(ValueError, match="duplicate"):
        read_csv_frame(path, date_column="observed")
