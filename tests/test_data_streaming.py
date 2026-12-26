import pytest

from forecast_update.data.loaders.csv import iter_csv_frames, read_future_csv


def test_chunked_csv_reader_preserves_global_chronology(tmp_path):
    source = tmp_path / "history.csv"
    source.write_text(
        "date,target,value\n"
        "2026-01-01,1,10\n"
        "2026-01-02,2,11\n"
        "2026-01-03,3,12\n"
        "2026-01-04,4,13\n"
        "2026-01-05,5,14\n",
        encoding="utf-8",
    )
    chunks = list(iter_csv_frames(source, chunksize=2))
    assert [len(chunk) for chunk in chunks] == [2, 2, 1]
    assert sum(len(chunk) for chunk in chunks) == 5
    assert all(chunk["date"].is_monotonic_increasing for chunk in chunks)


def test_chunked_csv_reader_rejects_cross_batch_time_overlap(tmp_path):
    source = tmp_path / "overlap.csv"
    source.write_text(
        "date,target\n"
        "2026-01-01,1\n"
        "2026-01-02,2\n"
        "2026-01-02,3\n",
        encoding="utf-8",
    )
    reader = iter_csv_frames(source, chunksize=2)
    next(reader)
    with pytest.raises(ValueError, match="globally chronological"):
        next(reader)


def test_future_csv_reader_requires_exact_columns_and_finite_values(tmp_path):
    source = tmp_path / "future.csv"
    source.write_text(
        "date,promotion,temperature\n"
        "2026-02-01,0,21.5\n"
        "2026-02-02,1,22.0\n",
        encoding="utf-8",
    )
    result = read_future_csv(source, feature_columns=("promotion", "temperature"))
    assert result.columns.tolist() == ["date", "promotion", "temperature"]
    assert len(result) == 2
    source.write_text("date,promotion\n2026-02-01,NaN\n", encoding="utf-8")
    with pytest.raises(ValueError, match="finite numeric"):
        read_future_csv(source, feature_columns=("promotion",))
    source.write_text("date,target\n2026-02-01,1\n", encoding="utf-8")
    with pytest.raises(ValueError, match="exactly"):
        read_future_csv(source, feature_columns=())



def test_chunked_csv_reader_rejects_header_without_data_rows(tmp_path):
    source = tmp_path / "empty.csv"
    source.write_text("date,target\n", encoding="utf-8")
    with pytest.raises(ValueError, match="at least one data row"):
        list(iter_csv_frames(source, chunksize=2))
